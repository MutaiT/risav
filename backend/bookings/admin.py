from django.contrib import admin

from .models import Booking, CreditNote, Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['name', 'phone', 'business', 'no_show_count']
    list_filter = ['business']
    search_fields = ['name', 'phone']


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['code', 'customer', 'service', 'staff', 'start', 'status', 'deposit_amount', 'business']
    list_filter = ['status', 'source', 'business']
    search_fields = ['customer__name', 'customer__phone', 'public_ref']
    date_hierarchy = 'start'
    readonly_fields = ['public_ref', 'policy_snapshot', 'created_at', 'updated_at']


@admin.register(CreditNote)
class CreditNoteAdmin(admin.ModelAdmin):
    list_display = ['customer', 'amount', 'from_booking', 'used_on', 'business']
    list_filter = ['business']
