import logging

from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .daraja import DarajaClient, DarajaError
from .models import Payment
from .services import mark_failed, mark_paid, receipt_from_callback

logger = logging.getLogger(__name__)

# Safaricom only needs to know we received it. Anything else makes it retry.
ACCEPTED = {'ResultCode': 0, 'ResultDesc': 'Accepted'}


@api_view(['POST'])
@authentication_classes([])   # Safaricom has no session or CSRF token
@permission_classes([AllowAny])
def stk_callback(request, token):
    """Safaricom posts the result of an M-Pesa prompt here.

    Callbacks are not signed, so nothing in the body is trusted until checked:
    the secret token in the URL, the CheckoutRequestID, the amount, and finally
    an STK Query straight to Safaricom. We always answer 200.
    """
    payment = Payment.objects.filter(callback_token=token).first()
    if payment is None:
        logger.warning('Callback with unknown token')
        return Response(ACCEPTED)

    try:
        callback = request.data['Body']['stkCallback']
        checkout_id = callback['CheckoutRequestID']
        result_code = int(callback['ResultCode'])
    except (KeyError, TypeError, ValueError):
        logger.warning('Malformed callback for payment %s', payment.pk)
        return Response(ACCEPTED)

    if checkout_id != payment.checkout_request_id:
        logger.warning('Callback CheckoutRequestID does not match payment %s', payment.pk)
        return Response(ACCEPTED)

    payment.raw_callback = request.data
    payment.save(update_fields=['raw_callback', 'updated_at'])

    if result_code != 0:
        mark_failed(payment, result_code, callback.get('ResultDesc', ''))
        return Response(ACCEPTED)

    details = receipt_from_callback(request.data)
    try:
        amount = int(float(details.get('Amount', 0)))
    except (TypeError, ValueError):
        amount = 0
    if amount != payment.amount:
        logger.warning('Callback amount %s does not match payment %s (KES %s)', amount, payment.pk, payment.amount)
        return Response(ACCEPTED)

    # Last check: ask Safaricom ourselves before treating the booking as paid.
    try:
        result = DarajaClient.from_settings().stk_query(checkout_id)
    except DarajaError:
        result = None
    if result and result[0] == 0:
        mark_paid(payment, details.get('MpesaReceiptNumber'))
    # Otherwise it stays pending; the customer's status poll asks Safaricom again.
    return Response(ACCEPTED)
