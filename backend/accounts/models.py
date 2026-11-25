from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Django's normal user plus the business they belong to.

    Created as a custom model on day 1 because swapping it later is painful.
    """

    ROLE_CHOICES = [
        ('owner', 'Owner'),
        ('staff', 'Staff'),
    ]

    # Empty only for platform admins (superusers).
    business = models.ForeignKey(
        'tenants.Business', on_delete=models.CASCADE,
        null=True, blank=True, related_name='users',
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='owner')
    phone = models.CharField(max_length=15, blank=True)
