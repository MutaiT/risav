from django.contrib import admin

from .models import Business, DarajaCredential, DepositPolicy


class DepositPolicyInline(admin.StackedInline):
    model = DepositPolicy
    can_delete = False


@admin.register(Business)
class BusinessAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'phone', 'plan', 'is_active', 'created_at']
    list_filter = ['plan', 'is_active']
    search_fields = ['name', 'slug', 'phone']
    prepopulated_fields = {'slug': ['name']}
    inlines = [DepositPolicyInline]


@admin.register(DarajaCredential)
class DarajaCredentialAdmin(admin.ModelAdmin):
    list_display = ['business', 'shortcode_type', 'shortcode', 'environment', 'verified_at']
    list_filter = ['environment', 'shortcode_type']
