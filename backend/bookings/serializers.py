from datetime import timedelta

from django.utils import timezone
from rest_framework import serializers

from catalog.models import Service
from payments.models import Payment
from scheduling.models import StaffMember
from tenants.models import Business

from .models import Booking
from .phone import normalize_phone

MAX_DAYS_AHEAD = 60


# --- Public booking page (no login). Only show what a customer needs. ---

class PublicServiceSerializer(serializers.ModelSerializer):
    deposit = serializers.SerializerMethodField()

    class Meta:
        model = Service
        fields = ['id', 'name', 'description', 'duration_min', 'price', 'deposit']

    def get_deposit(self, obj):
        return obj.deposit_amount()


class PublicStaffSerializer(serializers.ModelSerializer):
    services = serializers.SerializerMethodField()

    class Meta:
        model = StaffMember
        fields = ['id', 'name', 'services']

    def get_services(self, obj):
        return [s.id for s in obj.services.all() if s.is_active]


class PublicBusinessSerializer(serializers.ModelSerializer):
    services = serializers.SerializerMethodField()
    staff = serializers.SerializerMethodField()
    policy = serializers.SerializerMethodField()

    class Meta:
        model = Business
        fields = ['name', 'slug', 'location', 'services', 'staff', 'policy']

    def get_services(self, obj):
        return PublicServiceSerializer(obj.services.filter(is_active=True), many=True).data

    def get_staff(self, obj):
        staff = obj.staff.filter(is_active=True).prefetch_related('services')
        return PublicStaffSerializer(staff, many=True).data

    def get_policy(self, obj):
        # Shown before paying, so the customer knows the cancellation rules.
        return {
            'cancel_window_hours': obj.policy.cancel_window_hours,
            'late_cancel_rule': obj.policy.get_late_cancel_rule_display(),
        }


class SlotQuerySerializer(serializers.Serializer):
    """Checks the ?service=&staff=&date= query string."""

    service = serializers.IntegerField()
    staff = serializers.IntegerField(required=False)
    date = serializers.DateField()

    def validate_date(self, value):
        today = timezone.localdate()
        if value < today:
            raise serializers.ValidationError('That date has passed.')
        if value > today + timedelta(days=MAX_DAYS_AHEAD):
            raise serializers.ValidationError(f'Bookings open {MAX_DAYS_AHEAD} days ahead.')
        return value


class BookingRequestSerializer(serializers.Serializer):
    """What the customer sends from the booking page."""

    service = serializers.IntegerField()
    staff = serializers.IntegerField()
    start = serializers.DateTimeField()
    name = serializers.CharField(max_length=100)
    phone = serializers.CharField(max_length=20)
    email = serializers.EmailField(required=False, allow_blank=True)

    def validate_phone(self, value):
        try:
            return normalize_phone(value)
        except ValueError as exc:
            raise serializers.ValidationError(str(exc))


# --- Owner dashboard ---

class OwnerBookingSerializer(serializers.ModelSerializer):
    code = serializers.CharField(read_only=True)
    customer = serializers.CharField(source='customer.name')
    customer_phone = serializers.CharField(source='customer.phone')
    no_show_count = serializers.IntegerField(source='customer.no_show_count')
    service = serializers.CharField(source='service.name')
    staff = serializers.CharField(source='staff.name')
    status_label = serializers.CharField(source='get_status_display')
    balance_due = serializers.IntegerField(read_only=True)
    paid = serializers.SerializerMethodField()

    class Meta:
        model = Booking
        fields = ['id', 'code', 'start', 'end', 'status', 'status_label', 'source',
                  'customer', 'customer_phone', 'no_show_count', 'service', 'staff',
                  'total_price', 'deposit_amount', 'credit_applied', 'paid', 'balance_due']

    def get_paid(self, obj):
        # paid_total is added by the list view with one query (annotate), not one per row.
        # The database sum is None when there are no payments yet.
        return getattr(obj, 'paid_total', None) or 0


class MarkPaidSerializer(serializers.Serializer):
    method = serializers.ChoiceField(choices=['paybill', 'cash'])
    mpesa_receipt = serializers.CharField(max_length=20, required=False, allow_blank=True)

    def validate_mpesa_receipt(self, value):
        value = value.strip().upper()
        if value and Payment.objects.filter(mpesa_receipt=value).exists():
            raise serializers.ValidationError('This M-Pesa receipt has already been used.')
        return value
