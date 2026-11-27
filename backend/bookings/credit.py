"""Credit from earlier deposits, used up automatically at the customer's next booking.

A CreditNote is used by pointing its used_on at a booking. If that booking never
goes ahead (the hold runs out, or it is cancelled before paying), used_on is
cleared again, so the customer gets the credit back.
"""

from django.db.models import Q
from django.utils import timezone

from .models import CreditNote


def available_credit(customer, now=None):
    now = now or timezone.now()
    return (CreditNote.objects.filter(business=customer.business, customer=customer, used_on__isnull=True)
            .filter(Q(expires_at__isnull=True) | Q(expires_at__gt=now))
            .order_by('created_at'))  # oldest credit first


def use_credit(booking):
    """Put the customer's credit towards this booking's deposit. Returns the KES used.

    Call it inside the booking transaction, so two bookings can't spend the same credit.
    """
    needed = booking.due_now
    used = 0
    for note in available_credit(booking.customer):
        if used >= needed:
            break
        take = min(note.amount, needed - used)
        if take < note.amount:
            # Only part of this note is needed: split it, and the rest stays as credit.
            CreditNote.objects.create(business=note.business, customer=note.customer,
                                      amount=note.amount - take, from_booking=note.from_booking,
                                      expires_at=note.expires_at)
            note.amount = take
        note.used_on = booking
        note.save(update_fields=['amount', 'used_on'])
        used += take

    if used:
        booking.credit_applied += used
        booking.save(update_fields=['credit_applied', 'updated_at'])
    return used


def release_credit(booking):
    """The booking didn't go ahead before it was paid for: give its credit back."""
    CreditNote.objects.filter(used_on=booking).update(used_on=None)
    booking.credit_applied = 0
