from datetime import timedelta

from django.utils import timezone
from rest_framework import serializers

from catalog.models import Service
from scheduling.models import StaffMember
from tenants.models import Business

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
