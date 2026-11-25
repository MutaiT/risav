from datetime import timedelta

from django.conf import settings
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from catalog.models import Service
from payments.services import check_with_daraja, send_stk_push
from scheduling.models import StaffMember
from scheduling.slots import free_starts
from tenants.models import Business

from .models import Booking, Customer
from .phone import can_receive_stk, normalize_phone
from .serializers import BookingRequestSerializer, PublicBusinessSerializer, SlotQuerySerializer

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
            Booking.objects.filter(staff=staff).lapsed_holds().update(status='expired')

            if Booking.objects.overlapping(staff, start, blocked_until).exists():
                return taken
            if start not in free_starts(staff, service, timezone.localtime(start).date()):
                return Response({'detail': 'That is not a bookable time.'}, status=status.HTTP_400_BAD_REQUEST)

            customer, _ = Customer.objects.get_or_create(
                business=business, phone=data['phone'],
                defaults={'name': data['name'], 'email': data.get('email', '')},
            )
            booking = Booking.objects.create(
                business=business, staff=staff, customer=customer, service=service,
                start=start, end=end, blocked_until=blocked_until,
                status='pending_payment', source='online',
                total_price=service.price, deposit_amount=service.deposit_amount(),
                policy_snapshot=business.policy.as_snapshot(),
                hold_expires_at=timezone.now() + timedelta(minutes=settings.BOOKING_HOLD_MINUTES),
            )
    except IntegrityError:
        return taken  # the database constraint caught a clash the check missed

    # Sent after the transaction so the slow call to Safaricom doesn't hold the lock.
    if can_receive_stk(customer.phone):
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
            booking.status = 'expired'
            booking.save(update_fields=['status', 'updated_at'])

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
