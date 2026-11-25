from django.db import models


class Business(models.Model):
    """One salon, studio or artist using the app. Every other table points here."""

    PLAN_CHOICES = [
        ('free', 'Free'),
        ('pro', 'Pro'),
    ]

    name = models.CharField(max_length=120)
    # Used in the public booking link, e.g. /b/glam-by-wanjiku
    slug = models.SlugField(max_length=60, unique=True)
    phone = models.CharField(max_length=15, help_text='2547XXXXXXXX')
    location = models.CharField(max_length=160, blank=True)
    plan = models.CharField(max_length=10, choices=PLAN_CHOICES, default='free')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'businesses'

    def __str__(self):
        return self.name


class DepositPolicy(models.Model):
    """The business's rules. A copy is saved on every booking (policy_snapshot)."""

    DEPOSIT_TYPE_CHOICES = [
        ('fixed', 'Fixed amount (KES)'),
        ('percent', 'Percent of price'),
    ]
    LATE_CANCEL_CHOICES = [
        ('forfeit', 'Deposit is kept'),
        ('credit', 'Deposit becomes credit'),
    ]

    business = models.OneToOneField(Business, on_delete=models.CASCADE, related_name='policy')
    deposit_type = models.CharField(max_length=10, choices=DEPOSIT_TYPE_CHOICES, default='fixed')
    deposit_value = models.PositiveIntegerField(default=500, help_text='KES, or percent if percent')
    cancel_window_hours = models.PositiveIntegerField(default=24)
    late_cancel_rule = models.CharField(max_length=10, choices=LATE_CANCEL_CHOICES, default='forfeit')

    class Meta:
        verbose_name_plural = 'deposit policies'

    def __str__(self):
        return f'Policy for {self.business}'

    def deposit_for(self, price):
        """Deposit in whole shillings for a service price."""
        if self.deposit_type == 'percent':
            amount = price * self.deposit_value // 100
        else:
            amount = self.deposit_value
        return max(1, min(amount, price))  # never more than the price, never 0

    def as_snapshot(self):
        return {
            'deposit_type': self.deposit_type,
            'deposit_value': self.deposit_value,
            'cancel_window_hours': self.cancel_window_hours,
            'late_cancel_rule': self.late_cancel_rule,
        }


class DarajaCredential(models.Model):
    """The business's own Daraja app, so deposits go straight to their Paybill or Till.

    TODO (day 13): encrypt consumer_key, consumer_secret and passkey with Fernet.
    Until then the demo uses the sandbox keys from .env.
    """

    SHORTCODE_TYPE_CHOICES = [
        ('paybill', 'Paybill'),
        ('till', 'Till (Buy Goods)'),
    ]
    ENV_CHOICES = [
        ('sandbox', 'Sandbox'),
        ('live', 'Live'),
    ]

    business = models.OneToOneField(Business, on_delete=models.CASCADE, related_name='daraja')
    shortcode = models.CharField(max_length=10)
    shortcode_type = models.CharField(max_length=10, choices=SHORTCODE_TYPE_CHOICES, default='paybill')
    consumer_key = models.CharField(max_length=200)
    consumer_secret = models.CharField(max_length=200)
    passkey = models.CharField(max_length=200)
    environment = models.CharField(max_length=10, choices=ENV_CHOICES, default='sandbox')
    verified_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f'{self.business} ({self.get_shortcode_type_display()} {self.shortcode})'
