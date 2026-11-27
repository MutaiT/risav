from datetime import date, timedelta

from django.conf import settings
from django.db import IntegrityError, transaction
from django.db.models import F, Q, Sum
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from accounts.permissions import IsBusinessMember
from catalog.models import Service
from payments.services import check_with_daraja, record_manual_payment, send_stk_push
from scheduling.models import StaffMember
from scheduling.slots import free_starts
from tenants.models import Business

from .credit import release_credit, use_credit
from .models import Booking, CreditNote, Customer
from .phone import can_receive_stk, normalize_phone
from .serializers import (BookingRequestSerializer, MarkPaidSerializer, OwnerBookingSerializer,
                          PublicBusinessSerializer, SlotQuerySerializer)

# How long to wait before asking Daraja ourselves, and how often after that.
QUERY_AFTER = timedelta(seconds=20)
QUERY_EVERY = timedelta(seconds=10)
# Don't send a second prompt while the first may still be on the customer's screen.
RETRY_AFTER = timedelta(seconds=30)


def get_public_business(slug):
    return get_object_or_404(Business.objects.select_related('policy'), slug=slug, is_active=True)


def latest_stk_payment(booking):
    return booking.payments.filter(method='stk').order_by('-created_at').first()


def booking_status_data(booking):
    """What the pay screen shows. Used by create, status and retry."""
    now = timezone.now()
    payment = latest_stk_payment(booking)
    hold = booking.hold_expires_at if booking.status == 'pending_payment' else None
    return {
        'ref': booking.public_ref,
        'code': booking.code,
        'status': booking.status,
        'status_label': booking.get_status_display(),
        'business': booking.business.name,
        'service': booking.service.name,
        'staff': booking.staff.name,
        'start': timezone.localtime(booking.start).isoformat(),
        'deposit': booking.deposit_amount,
        'credit_applied': booking.credit_applied,
        'due_now': booking.due_now,  # deposit minus credit: what the M-Pesa prompt asks for
        'balance_due': booking.balance_due,
        'hold_expires_at': hold.isoformat() if hold else None,
        'seconds_left': max(0, int((hold - now).total_seconds())) if hold else 0,
        'payment': {'status': payment.status, 'message': payment.result_desc} if payment else None,
        # Fallback for Airtel/Telkom numbers or a failed prompt: pay by Paybill with the booking code.
        'paybill': {'business_number': settings.DARAJA_SHORTCODE, 'account': booking.code},
    }


# --- Public booking page (no login) ---

@api_view(['GET'])
@permission_classes([AllowAny])
def public_business(request, slug):
    """Everything the booking page needs to start: services, staff, rules."""
    business = get_public_business(slug)
    return Response(PublicBusinessSerializer(business).data)


@api_view(['GET'])
@permission_classes([AllowAny])
def public_slots(request, slug):
    """Free start times for one service on one day.

    With ?staff= the times are for that person. Without it ("anyone"),
    each time comes with the first free staff member who does the service.
    """
    business = get_public_business(slug)
    query = SlotQuerySerializer(data=request.query_params)
    query.is_valid(raise_exception=True)
    params = query.validated_data

    service = get_object_or_404(Service, pk=params['service'], business=business, is_active=True)
    staff = StaffMember.objects.filter(business=business, is_active=True, services=service)
    if 'staff' in params:
        staff = [get_object_or_404(staff, pk=params['staff'])]

    slots = {}
    for member in staff:  # ordered by name, so "anyone" picks the same person each time
        for start in free_starts(member, service, params['date']):
            slots.setdefault(start, member.id)

    return Response({
        'date': params['date'],
        'service': service.id,
        'slots': [
            {'start': timezone.localtime(start).isoformat(),
             'time': timezone.localtime(start).strftime('%H:%M'),
             'staff': staff_id}
            for start, staff_id in sorted(slots.items())
        ],
    })


@api_view(['POST'])
@authentication_classes([])  # anonymous customers; no session, so no CSRF token needed
@permission_classes([AllowAny])
def public_create_booking(request, slug):
    """Hold the slot for BOOKING_HOLD_MINUTES and send the M-Pesa prompt."""
    business = get_public_business(slug)
    serializer = BookingRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data

    service = get_object_or_404(Service, pk=data['service'], business=business, is_active=True)
    staff = get_object_or_404(StaffMember, pk=data['staff'], business=business, is_active=True, services=service)
    start = data['start']
    end = start + timedelta(minutes=service.duration_min)
    blocked_until = end + timedelta(minutes=service.buffer_min)
    taken = Response({'detail': 'Sorry, that time was just taken. Please pick another.'},
                     status=status.HTTP_409_CONFLICT)

    try:
        # IMMEDIATE mode: this takes the database write lock now, so two customers
        # booking the same slot at the same moment are handled one after the other.
        with transaction.atomic():
            # Old unpaid holds must not block the slot (or the unique constraint).
            Booking.objects.filter(staff=staff).lapsed_holds().expire()

            if Booking.objects.overlapping(staff, start, blocked_until).exists():
                return taken
            if start not in free_starts(staff, service, timezone.localtime(start).date()):
                return Response({'detail': 'That is not a bookable time.'}, status=status.HTTP_400_BAD_REQUEST)

            customer, _ = Customer.objects.get_or_create(
                business=business, phone=data['phone'],
                defaults={'name': data['name'], 'email': data.get('email', '')},
            )
            # Their own lapsed holds give their credit back before we look for it.
            Booking.objects.filter(customer=customer).lapsed_holds().expire()
            booking = Booking.objects.create(
                business=business, staff=staff, customer=customer, service=service,
                start=start, end=end, blocked_until=blocked_until,
                status='pending_payment', source='online',
                total_price=service.price, deposit_amount=service.deposit_amount(),
                policy_snapshot=business.policy.as_snapshot(),
                hold_expires_at=timezone.now() + timedelta(minutes=settings.BOOKING_HOLD_MINUTES),
            )
            # Credit from an earlier cancellation pays the deposit first.
            # If it covers all of it, there's nothing to pay and the booking is confirmed now.
            if use_credit(booking) and booking.due_now == 0:
                booking.status = 'confirmed'
                booking.hold_expires_at = None
                booking.save(update_fields=['status', 'hold_expires_at', 'updated_at'])
    except IntegrityError:
        return taken  # the database constraint caught a clash the check missed

    # Sent after the transaction so the slow call to Safaricom doesn't hold the lock.
    if booking.due_now and can_receive_stk(customer.phone):
        send_stk_push(booking, customer.phone)
    return Response(booking_status_data(booking), status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([AllowAny])
def public_booking_status(request, ref):
    """Polled by the pay screen every few seconds."""
    booking = get_object_or_404(Booking.objects.select_related('business', 'service', 'staff'), public_ref=ref)
    now = timezone.now()

    if booking.status == 'pending_payment':
        payment = latest_stk_payment(booking)
        # If the callback is late, ask Safaricom ourselves (not on every poll).
        if (payment and payment.status == 'pending' and payment.checkout_request_id
                and now - payment.created_at > QUERY_AFTER and now - payment.updated_at > QUERY_EVERY):
            check_with_daraja(payment)
            booking.refresh_from_db()
        if booking.status == 'pending_payment' and booking.hold_expires_at <= now:
            Booking.objects.filter(pk=booking.pk).expire()
            booking.refresh_from_db()

    return Response(booking_status_data(booking))


@api_view(['POST'])
@authentication_classes([])
@permission_classes([AllowAny])
def public_retry_payment(request, ref):
    """Send the M-Pesa prompt again, optionally to a different number."""
    booking = get_object_or_404(Booking.objects.select_related('business', 'service', 'staff', 'customer'),
                                public_ref=ref)
    now = timezone.now()
    if booking.status != 'pending_payment' or booking.hold_expires_at <= now:
        return Response({'detail': 'This booking is no longer waiting for payment.'}, status=status.HTTP_409_CONFLICT)

    payment = latest_stk_payment(booking)
    if payment and payment.status == 'pending' and payment.checkout_request_id:
        if now - payment.created_at < RETRY_AFTER:
            return Response({'detail': 'A prompt was just sent. Check your phone.'}, status=status.HTTP_409_CONFLICT)
        check_with_daraja(payment)  # the first prompt may have been paid after all
        booking.refresh_from_db()
        if booking.status != 'pending_payment':
            return Response(booking_status_data(booking))

    try:
        phone = normalize_phone(request.data.get('phone') or booking.customer.phone)
    except ValueError as exc:
        return Response({'phone': [str(exc)]}, status=status.HTTP_400_BAD_REQUEST)
    if not can_receive_stk(phone):
        return Response({'phone': ['This number cannot get an M-Pesa prompt. Use a Safaricom number or pay by Paybill.']},
                        status=status.HTTP_400_BAD_REQUEST)

    send_stk_push(booking, phone)
    return Response(booking_status_data(booking))


# --- Owner dashboard (logged in; owner or staff of this business) ---

def get_own_booking(request, pk):
    return get_object_or_404(
        Booking.objects.select_related('customer', 'service', 'staff', 'business'),
        pk=pk, business=request.user.business,
    )


def owner_booking_data(booking, message=''):
    booking.paid_total = booking.amount_paid()
    return {'booking': OwnerBookingSerializer(booking).data, 'message': message}


@api_view(['GET'])
@permission_classes([IsBusinessMember])
def owner_bookings(request):
    """Bookings for one day (?date=YYYY-MM-DD, default today), for the dashboard.

    Unpaid holds that ran out are hidden unless ?include_expired=1: the owner needs
    them only when a customer paid by Paybill late and must be marked paid by hand.
    """
    day = request.query_params.get('date')
    try:
        day = date.fromisoformat(day) if day else timezone.localdate()
    except ValueError:
        return Response({'date': ['Use the format YYYY-MM-DD.']}, status=status.HTTP_400_BAD_REQUEST)

    business = request.user.business
    # Holds are only marked expired when something touches them, so tidy up first.
    Booking.objects.filter(business=business).lapsed_holds().expire()

    bookings = (
        Booking.objects.filter(business=business, start__date=day)
        .select_related('customer', 'service', 'staff')
        .annotate(paid_total=Sum('payments__amount', filter=Q(payments__status='success')))
    )
    if request.query_params.get('include_expired') != '1':
        bookings = bookings.exclude(status='expired')
    return Response({'date': day, 'bookings': OwnerBookingSerializer(bookings, many=True).data})


@api_view(['POST'])
@permission_classes([IsBusinessMember])
def owner_complete(request, pk):
    booking = get_own_booking(request, pk)
    if booking.status != 'confirmed':
        return Response({'detail': 'Only confirmed bookings can be completed.'}, status=status.HTTP_400_BAD_REQUEST)
    booking.status = 'completed'
    booking.save(update_fields=['status', 'updated_at'])
    return Response(owner_booking_data(booking, f'Completed. Collect KES {booking.balance_due}.'))


@api_view(['POST'])
@permission_classes([IsBusinessMember])
def owner_no_show(request, pk):
    booking = get_own_booking(request, pk)
    if booking.status != 'confirmed':
        return Response({'detail': 'Only confirmed bookings can be marked as no-show.'}, status=status.HTTP_400_BAD_REQUEST)
    if timezone.now() < booking.start:
        return Response({'detail': 'The appointment has not started yet.'}, status=status.HTTP_400_BAD_REQUEST)
    with transaction.atomic():
        booking.status = 'no_show'
        booking.save(update_fields=['status', 'updated_at'])
        # F() adds 1 in the database, so two clicks at once can't lose a count.
        Customer.objects.filter(pk=booking.customer_id).update(no_show_count=F('no_show_count') + 1)
    # The deposit is kept: that is the whole point of taking one.
    return Response(owner_booking_data(booking, f'No-show recorded. Deposit of KES {booking.amount_paid() + booking.credit_applied} kept.'))


@api_view(['POST'])
@permission_classes([IsBusinessMember])
def owner_cancel(request, pk):
    """Cancel. Body: {"by": "customer"} (default) or {"by": "business"}."""
    booking = get_own_booking(request, pk)
    by = request.data.get('by', 'customer')
    if by not in ('customer', 'business'):
        return Response({'by': ['Use "customer" or "business".']}, status=status.HTTP_400_BAD_REQUEST)
    if booking.status not in ('pending_payment', 'confirmed'):
        return Response({'detail': 'This booking cannot be cancelled now.'}, status=status.HTTP_400_BAD_REQUEST)

    with transaction.atomic():
        if booking.status == 'pending_payment':
            release_credit(booking)  # never went ahead, so any credit it was using goes back
        # Credit used on this booking counts as deposit paid.
        paid = booking.amount_paid() + booking.credit_applied
        booking.status = 'cancelled'
        booking.save(update_fields=['status', 'credit_applied', 'updated_at'])
        if not paid:
            message = 'Cancelled. No deposit had been paid.'
        elif booking.deposit_on_cancel(by) == 'credit':
            CreditNote.objects.create(business=booking.business, customer=booking.customer,
                                      amount=paid, from_booking=booking)
            message = f'Cancelled. KES {paid} credit saved for {booking.customer.name}.'
        else:
            message = f'Cancelled late. Deposit of KES {paid} kept.'
    return Response(owner_booking_data(booking, message))


@api_view(['POST'])
@permission_classes([IsBusinessMember])
def owner_mark_paid(request, pk):
    """For deposits paid by Paybill by hand, or in cash. Body: {"method": "paybill"|"cash", "mpesa_receipt": "..."}"""
    booking = get_own_booking(request, pk)
    if booking.status not in ('pending_payment', 'expired'):
        return Response({'detail': 'This booking is not waiting for a deposit.'}, status=status.HTTP_400_BAD_REQUEST)
    serializer = MarkPaidSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    record_manual_payment(booking, serializer.validated_data['method'], serializer.validated_data.get('mpesa_receipt'))
    booking.refresh_from_db()
    if booking.status == 'confirmed':
        message = 'Deposit recorded. Booking confirmed.'
    else:
        message = 'Deposit recorded, but the slot was taken meanwhile, so it was saved as credit.'
    return Response(owner_booking_data(booking, message))
