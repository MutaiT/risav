import secrets

from django.db import models


def new_callback_token():
    """Secret part of the Daraja callback URL. Daraja doesn't sign callbacks,
    so an unknown token is rejected before anything else is checked."""
    return secrets.token_urlsafe(32)


class Payment(models.Model):
    METHOD_CHOICES = [
        ('stk', 'M-Pesa prompt (STK Push)'),
        ('paybill', 'Paybill, entered by hand'),
        ('cash', 'Cash'),
    ]
    STATUS_CHOICES = [
        ('pending', 'Waiting for customer'),
        ('success', 'Paid'),
        ('failed', 'Failed or cancelled'),
    ]

    business = models.ForeignKey('tenants.Business', on_delete=models.CASCADE, related_name='payments')
    booking = models.ForeignKey('bookings.Booking', on_delete=models.PROTECT, related_name='payments')
    method = models.CharField(max_length=10, choices=METHOD_CHOICES, default='stk')
    amount = models.PositiveIntegerField(help_text='KES')
    phone = models.CharField(max_length=12, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')

    # Daraja fields
    checkout_request_id = models.CharField(max_length=100, unique=True, null=True, blank=True)
    callback_token = models.CharField(max_length=64, unique=True, default=new_callback_token, editable=False)
    mpesa_receipt = models.CharField(max_length=20, unique=True, null=True, blank=True)
    result_code = models.IntegerField(null=True, blank=True)
    result_desc = models.CharField(max_length=255, blank=True)
    raw_callback = models.JSONField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.get_method_display()} KES {self.amount} for {self.booking.code} ({self.status})'
