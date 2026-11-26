from rest_framework import serializers

from .models import DepositPolicy


class DepositPolicySerializer(serializers.ModelSerializer):
    class Meta:
        model = DepositPolicy
        fields = ['deposit_type', 'deposit_value', 'cancel_window_hours', 'late_cancel_rule']

    def validate(self, attrs):
        deposit_type = attrs.get('deposit_type', getattr(self.instance, 'deposit_type', 'fixed'))
        value = attrs.get('deposit_value', getattr(self.instance, 'deposit_value', 0))
        # A zero deposit would let people book for free, which is the problem we're solving.
        if value < 1:
            raise serializers.ValidationError({'deposit_value': 'The deposit must be at least 1.'})
        if deposit_type == 'percent' and value > 100:
            raise serializers.ValidationError({'deposit_value': 'A percent deposit can be at most 100.'})
        if attrs.get('cancel_window_hours', 0) > 24 * 14:
            raise serializers.ValidationError({'cancel_window_hours': 'Use at most 336 hours (14 days).'})
        return attrs
