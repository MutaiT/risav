from django.contrib import admin

from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['booking', 'method', 'amount', 'phone', 'status', 'mpesa_receipt', 'created_at']
    list_filter = ['status', 'method', 'business']
    search_fields = ['mpesa_receipt', 'checkout_request_id', 'phone']
    readonly_fields = ['callback_token', 'raw_callback', 'created_at', 'updated_at']
