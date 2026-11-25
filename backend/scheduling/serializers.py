from rest_framework import serializers

from catalog.models import Service

from .models import StaffMember, WorkingHours


class WorkingHoursSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkingHours
        fields = ['id', 'weekday', 'start_time', 'end_time']

    def validate(self, attrs):
        start = attrs.get('start_time', getattr(self.instance, 'start_time', None))
        end = attrs.get('end_time', getattr(self.instance, 'end_time', None))
        # Checked here so the owner gets a clear message instead of a database error.
        if start and end and end <= start:
            raise serializers.ValidationError({'end_time': 'Must be after the start time.'})
        return attrs


class StaffSerializer(serializers.ModelSerializer):
    hours = WorkingHoursSerializer(many=True, read_only=True)
    services = serializers.PrimaryKeyRelatedField(many=True, queryset=Service.objects.none(), required=False)

    class Meta:
        model = StaffMember
        fields = ['id', 'name', 'services', 'is_active', 'hours']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only this business's services can be picked, so another
        # business's service id is rejected as "does not exist".
        business = self.context.get('business')
        if business is not None:
            self.fields['services'].child_relation.queryset = Service.objects.filter(business=business)
