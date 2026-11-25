from django.db import models


class StaffMember(models.Model):
    """A person whose time can be booked. A solo artist is one staff member."""

    business = models.ForeignKey('tenants.Business', on_delete=models.CASCADE, related_name='staff')
    # Optional login for staff who use the dashboard.
    user = models.OneToOneField(
        'accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='staff_profile',
    )
    name = models.CharField(max_length=100)
    services = models.ManyToManyField('catalog.Service', related_name='staff', blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class WorkingHours(models.Model):
    """One working block on one weekday, e.g. Monday 08:00 to 18:00."""

    WEEKDAY_CHOICES = [
        (0, 'Monday'), (1, 'Tuesday'), (2, 'Wednesday'), (3, 'Thursday'),
        (4, 'Friday'), (5, 'Saturday'), (6, 'Sunday'),
    ]

    staff = models.ForeignKey(StaffMember, on_delete=models.CASCADE, related_name='hours')
    weekday = models.PositiveSmallIntegerField(choices=WEEKDAY_CHOICES)
    start_time = models.TimeField()
    end_time = models.TimeField()

    class Meta:
        ordering = ['staff', 'weekday', 'start_time']
        verbose_name_plural = 'working hours'
        constraints = [
            models.CheckConstraint(condition=models.Q(end_time__gt=models.F('start_time')), name='hours_end_after_start'),
        ]

    def __str__(self):
        return f'{self.staff} {self.get_weekday_display()} {self.start_time:%H:%M}-{self.end_time:%H:%M}'
