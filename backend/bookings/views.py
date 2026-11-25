from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from catalog.models import Service
from scheduling.models import StaffMember
from scheduling.slots import free_starts
from tenants.models import Business

from .serializers import PublicBusinessSerializer, SlotQuerySerializer


def get_public_business(slug):
    return get_object_or_404(Business.objects.select_related('policy'), slug=slug, is_active=True)


@api_view(['GET'])
@permission_classes([AllowAny])
def public_business(request, slug):
    """Everything the booking page needs to start: services, staff, rules."""
    business = get_public_business(slug)
    return Response(PublicBusinessSerializer(business).data)


@api_view(['GET'])
@permission_classes([AllowAny])
def public_slots(request, slug):
    """Free start times for one service on one day.

    With ?staff= the times are for that person. Without it ("anyone"),
    each time comes with the first free staff member who does the service.
    """
    business = get_public_business(slug)
    query = SlotQuerySerializer(data=request.query_params)
    query.is_valid(raise_exception=True)
    params = query.validated_data

    service = get_object_or_404(Service, pk=params['service'], business=business, is_active=True)
    staff = StaffMember.objects.filter(business=business, is_active=True, services=service)
    if 'staff' in params:
        staff = [get_object_or_404(staff, pk=params['staff'])]

    slots = {}
    for member in staff:  # ordered by name, so "anyone" picks the same person each time
        for start in free_starts(member, service, params['date']):
            slots.setdefault(start, member.id)

    return Response({
        'date': params['date'],
        'service': service.id,
        'slots': [
            {'start': timezone.localtime(start).isoformat(),
             'time': timezone.localtime(start).strftime('%H:%M'),
             'staff': staff_id}
            for start, staff_id in sorted(slots.items())
        ],
    })
