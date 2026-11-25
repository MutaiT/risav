from django.db import models


class Service(models.Model):
    """Something a customer can book, e.g. 'Knotless braids, medium'."""

    business = models.ForeignKey('tenants.Business', on_delete=models.CASCADE, related_name='services')
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    duration_min = models.PositiveIntegerField(help_text='Minutes')
    price = models.PositiveIntegerField(help_text='KES')
    # Leave empty to use the business's deposit policy.
    deposit_override = models.PositiveIntegerField(null=True, blank=True, help_text='KES')
    # Clean-up time after the appointment, blocked on the calendar.
    buffer_min = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.duration_min} min, KES {self.price})'

    def deposit_amount(self):
        if self.deposit_override:
            return min(self.deposit_override, self.price)
        return self.business.policy.deposit_for(self.price)
