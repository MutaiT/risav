import logging

from django.conf import settings
from django.db import IntegrityError, transaction

from bookings.credit import use_credit
from bookings.models import Booking, CreditNote

from .daraja import DarajaClient, DarajaError
from .models import Payment

logger = logging.getLogger(__name__)

FRIENDLY_RESULTS = {
    1: 'Not enough M-Pesa balance.',
    1032: 'The M-Pesa prompt was cancelled.',
    1037: 'The M-Pesa prompt timed out. Make sure your phone is on and try again.',
    2001: 'Wrong M-Pesa PIN.',
}


def callback_url(payment):
    if not settings.PUBLIC_BASE_URL:
        raise DarajaError('PUBLIC_BASE_URL is not set in .env, so M-Pesa cannot reach us.')
    return f'{settings.PUBLIC_BASE_URL.rstrip("/")}/api/payments/callback/{payment.callback_token}/'


def receipt_from_callback(raw):
    try:
        items = raw['Body']['stkCallback']['CallbackMetadata']['Item']
        return {item['Name']: item.get('Value') for item in items}
    except (KeyError, TypeError):
        return {}


def send_stk_push(booking, phone):
    payment = Payment.objects.create(
        business=booking.business, booking=booking, method='stk',
        amount=booking.due_now, phone=phone,
    )
    try:
        client = DarajaClient.from_settings()
        payment.checkout_request_id = client.stk_push(phone, payment.amount, booking.code, callback_url(payment))
    except DarajaError as exc:
        payment.status = 'failed'
        payment.result_desc = str(exc)[:255]
    payment.save()
    return payment


def record_manual_payment(booking, method, receipt=''):
    payment = Payment.objects.create(
        business=booking.business, booking=booking, method=method,
        amount=booking.due_now, phone=booking.customer.phone,
    )
    return mark_paid(payment, receipt or None)


def mark_failed(payment, result_code, result_desc):
    if payment.status != 'pending':
        return
    payment.status = 'failed'
    payment.result_code = result_code
    payment.result_desc = FRIENDLY_RESULTS.get(result_code, result_desc)[:255]
    payment.save()


def mark_paid(payment, receipt=None):
    with transaction.atomic():
        payment = Payment.objects.select_related('booking').get(pk=payment.pk)
        if payment.status == 'success':
            if receipt and not payment.mpesa_receipt:
                payment.mpesa_receipt = receipt
                try:
                    with transaction.atomic():
                        payment.save(update_fields=['mpesa_receipt', 'updated_at'])
                except IntegrityError:
                    pass
            return payment
        if receipt and Payment.objects.filter(mpesa_receipt=receipt).exists():
            logger.warning('M-Pesa receipt %s already used; ignoring', receipt)
            return payment

        payment.status = 'success'
        payment.result_code = 0
        payment.result_desc = 'Paid'
        payment.mpesa_receipt = receipt or None
        payment.save()
        confirm_booking(payment.booking, payment.amount)
    return payment


def confirm_booking(booking, amount_paid):
    if booking.status == 'confirmed':
        return
    if booking.status in ('pending_payment', 'expired'):
        clash = (Booking.objects.overlapping(booking.staff, booking.start, booking.blocked_until)
                 .exclude(pk=booking.pk).exists())
        if not clash:
            if amount_paid < booking.due_now:
                use_credit(booking)
                booking.deposit_amount = min(booking.deposit_amount, amount_paid + booking.credit_applied)
                booking.save(update_fields=['deposit_amount', 'updated_at'])
            booking.status = 'confirmed'
            booking.hold_expires_at = None
            booking.save(update_fields=['status', 'hold_expires_at', 'updated_at'])
            return
    CreditNote.objects.create(business=booking.business, customer=booking.customer,
                              amount=amount_paid, from_booking=booking)
    if booking.status == 'pending_payment':
        Booking.objects.filter(pk=booking.pk).expire()


def check_with_daraja(payment):
    try:
        result = DarajaClient.from_settings().stk_query(payment.checkout_request_id)
    except DarajaError as exc:
        logger.warning('STK query failed for payment %s: %s', payment.pk, exc)
        result = None
    if result is None:
        payment.save(update_fields=['updated_at'])
        return
    code, desc = result
    if code == 0:
        receipt = receipt_from_callback(payment.raw_callback).get('MpesaReceiptNumber')
        mark_paid(payment, receipt)
    else:
        mark_failed(payment, code, desc)
