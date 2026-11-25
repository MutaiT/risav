from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'business', 'role', 'is_staff']
    list_filter = ['role', 'business', 'is_staff']
    fieldsets = UserAdmin.fieldsets + (
        ('Business', {'fields': ('business', 'role', 'phone')}),
    )
