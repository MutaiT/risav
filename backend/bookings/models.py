import secrets
from datetime import timedelta

from django.db import models
from django.db.models import Q
from django.utils import timezone

ACTIVE_STATUSES = ['pending_payment', 'confirmed']


def new_public_ref():
    """Random, unguessable reference used in public URLs (customers never see the pk)."""
    return secrets.token_urlsafe(8)


class Customer(models.Model):
    """A person who books. Belongs to one business, so no-show history stays private to it."""

    business = models.ForeignKey('tenants.Business', on_delete=models.CASCADE, related_name='customers')
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=12, help_text='2547XXXXXXXX')
    email = models.EmailField(blank=True)
    no_show_count = models.PositiveIntegerField(default=0)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        constraints = [
            models.UniqueConstraint(fields=['business', 'phone'], name='one_customer_per_phone_per_business'),
        ]

    def __str__(self):
        return f'{self.name} ({self.phone})'

    def credit_balance(self):
        return sum(c.amount for c in self.credits.filter(used_on__isnull=True))


class BookingQuerySet(models.QuerySet):
    def active(self, now=None):
        """Bookings that take up time: confirmed, or still inside their payment hold.

        A pending booking whose hold has run out counts as free straight away,
        so the calendar is right even before the expire_holds command runs.
        """
        now = now or timezone.now()
        return self.filter(Q(status='confirmed') | Q(status='pending_payment', hold_expires_at__gt=now))

    def lapsed_holds(self, now=None):
        """Pending bookings whose payment hold has run out."""
        return self.filter(status='pending_payment', hold_expires_at__lte=now or timezone.now())

    def expire(self):
        """Mark these bookings expired and give back any credit they were using."""
        ids = list(self.values_list('pk', flat=True))
        if not ids:
            return 0
        CreditNote.objects.filter(used_on__in=ids).update(used_on=None)
        return Booking.objects.filter(pk__in=ids).update(status='expired', credit_applied=0, updated_at=timezone.now())

    def overlapping(self, staff, start, blocked_until):
        return self.active().filter(staff=staff, start__lt=blocked_until, blocked_until__gt=start)


class Booking(models.Model):
    STATUS_CHOICES = [
        ('pending_payment', 'Waiting for deposit'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('no_show', 'No-show'),
        ('expired', 'Expired (not paid)'),
    ]
    SOURCE_CHOICES = [
        ('online', 'Online'),
        ('walk_in', 'Walk-in or phone'),
    ]

    business = models.ForeignKey('tenants.Business', on_delete=models.CASCADE, related_name='bookings')
    staff = models.ForeignKey('scheduling.StaffMember', on_delete=models.PROTECT, related_name='bookings')
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name='bookings')
    service = models.ForeignKey('catalog.Service', on_delete=models.PROTECT, related_name='bookings')

    start = models.DateTimeField()
    end = models.DateTimeField(help_text='When the appointment ends')
    blocked_until = models.DateTimeField(help_text='end + the service buffer; used for overlap checks')

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending_payment')
    source = models.CharField(max_length=10, choices=SOURCE_CHOICES, default='online')
    total_price = models.PositiveIntegerField(help_text='KES')
    deposit_amount = models.PositiveIntegerField(help_text='KES, 0 for walk-ins without deposit')
    credit_applied = models.PositiveIntegerField(default=0, help_text='KES of credit used')
    # The rules the customer agreed to, copied from DepositPolicy at booking time.
    policy_snapshot = models.JSONField(default=dict)
    hold_expires_at = models.DateTimeField(null=True, blank=True)
    public_ref = models.CharField(max_length=16, unique=True, default=new_public_ref, editable=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = BookingQuerySet.as_manager()

    class Meta:
        ordering = ['start']
        constraints = [
            # Last line of defence against double-booking (SQLite supports partial indexes).
            # The overlap check in the booking code catches partial overlaps; this catches
            # two bookings at the exact same start for the same person.
            models.UniqueConstraint(
                fields=['staff', 'start'],
                condition=Q(status__in=ACTIVE_STATUSES),
                name='one_active_booking_per_staff_start',
            ),
            models.CheckConstraint(condition=Q(end__gt=models.F('start')), name='booking_end_after_start'),
        ]
        indexes = [
            models.Index(fields=['business', 'start']),
            models.Index(fields=['staff', 'start']),
        ]

    @property
    def code(self):
        """Friendly code for people, e.g. 42 -> BK-0042. Also the Paybill account number."""
        return f'BK-{self.pk:04d}' if self.pk else 'BK-new'

    @property
    def due_now(self):
        """What the customer still has to send by M-Pesa: the deposit minus any credit used."""
        return self.deposit_amount - self.credit_applied

    @property
    def balance_due(self):
        # Credit counts as part of the deposit, so the balance is the same either way.
        return self.total_price - self.deposit_amount

    def amount_paid(self):
        return sum(p.amount for p in self.payments.filter(status='success'))

    def deposit_on_cancel(self, by, now=None):
        """'credit' or 'kept': what happens to the paid deposit when this booking is cancelled.

        Uses policy_snapshot (the rules the customer agreed to), not today's policy.
        """
        if by == 'business':
            return 'credit'  # not the customer's fault
        now = now or timezone.now()
        window = timedelta(hours=self.policy_snapshot.get('cancel_window_hours', 24))
        if self.start - now >= window:
            return 'credit'  # cancelled early enough
        return 'credit' if self.policy_snapshot.get('late_cancel_rule') == 'credit' else 'kept'

    def __str__(self):
        return f'{self.code} {self.customer.name} {timezone.localtime(self.start):%d %b %H:%M}'


class CreditNote(models.Model):
    """A deposit kept by the business that the customer can use next time.

    The platform never holds money, so instead of refunds we give credit.
    """

    business = models.ForeignKey('tenants.Business', on_delete=models.CASCADE, related_name='credits')
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='credits')
    amount = models.PositiveIntegerField(help_text='KES')
    from_booking = models.ForeignKey(Booking, on_delete=models.SET_NULL, null=True, related_name='credits_created')
    used_on = models.ForeignKey(Booking, on_delete=models.SET_NULL, null=True, blank=True, related_name='credits_used')
    expires_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'KES {self.amount} credit for {self.customer.name}'
