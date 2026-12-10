from django.db.models import Q
from django.utils import timezone

from .models import CreditNote


def available_credit(customer, now=None):
    now = now or timezone.now()
    return (CreditNote.objects.filter(business=customer.business, customer=customer, used_on__isnull=True)
            .filter(Q(expires_at__isnull=True) | Q(expires_at__gt=now))
            .order_by('created_at'))


def use_credit(booking):
    needed = booking.due_now
    used = 0
    for note in available_credit(booking.customer):
        if used >= needed:
            break
        take = min(note.amount, needed - used)
        if take < note.amount:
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
    CreditNote.objects.filter(used_on=booking).update(used_on=None)
    booking.credit_applied = 0
