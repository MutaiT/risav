from rest_framework import serializers

from .models import Service


class ServiceSerializer(serializers.ModelSerializer):
    # Worked out from the override or the business policy, so the owner sees the real number.
    deposit = serializers.SerializerMethodField()

    class Meta:
        model = Service
        fields = ['id', 'name', 'description', 'duration_min', 'price',
                  'deposit_override', 'buffer_min', 'is_active', 'deposit']

    def get_deposit(self, obj):
        return obj.deposit_amount()

    def validate_duration_min(self, value):
        if value < 5:
            raise serializers.ValidationError('A service must be at least 5 minutes.')
        return value

    def validate(self, attrs):
        # On PATCH a field may be missing, so fall back to the saved value.
        price = attrs.get('price', getattr(self.instance, 'price', None))
        override = attrs.get('deposit_override', getattr(self.instance, 'deposit_override', None))
        if override and price is not None and override > price:
            raise serializers.ValidationError({'deposit_override': 'The deposit cannot be more than the price.'})
        return attrs
