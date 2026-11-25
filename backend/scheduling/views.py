from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from accounts.permissions import IsBusinessOwner

from .models import StaffMember, WorkingHours
from .serializers import StaffSerializer, WorkingHoursSerializer


@api_view(['GET', 'POST'])
@permission_classes([IsBusinessOwner])
def staff_list(request):
    business = request.user.business
    if request.method == 'GET':
        staff = StaffMember.objects.filter(business=business).prefetch_related('services', 'hours')
        return Response(StaffSerializer(staff, many=True).data)

    serializer = StaffSerializer(data=request.data, context={'business': business})
    serializer.is_valid(raise_exception=True)
    serializer.save(business=business)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['GET', 'PATCH', 'DELETE'])
@permission_classes([IsBusinessOwner])
def staff_detail(request, pk):
    business = request.user.business
    member = get_object_or_404(StaffMember, pk=pk, business=business)

    if request.method == 'GET':
        return Response(StaffSerializer(member).data)

    if request.method == 'PATCH':
        serializer = StaffSerializer(member, data=request.data, partial=True, context={'business': business})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    # DELETE: keep people who have bookings, just hide them from the booking page.
    if member.bookings.exists():
        member.is_active = False
        member.save(update_fields=['is_active'])
    else:
        member.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['GET', 'POST'])
@permission_classes([IsBusinessOwner])
def hours_list(request, staff_pk):
    member = get_object_or_404(StaffMember, pk=staff_pk, business=request.user.business)
    if request.method == 'GET':
        return Response(WorkingHoursSerializer(member.hours.all(), many=True).data)

    serializer = WorkingHoursSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save(staff=member)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['PATCH', 'DELETE'])
@permission_classes([IsBusinessOwner])
def hours_detail(request, pk):
    # Working hours have no business field, so check it through the staff member.
    block = get_object_or_404(WorkingHours, pk=pk, staff__business=request.user.business)

    if request.method == 'PATCH':
        serializer = WorkingHoursSerializer(block, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    block.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)
