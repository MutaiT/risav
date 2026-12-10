from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from accounts.permissions import IsBusinessOwner

from .models import Service
from .serializers import ServiceSerializer


@api_view(['GET', 'POST'])
@permission_classes([IsBusinessOwner])
def service_list(request):
    business = request.user.business # Data Isolation - Business always comes from request.user.business
    if request.method == 'GET':
        services = Service.objects.filter(business=business).select_related('business__policy')
        return Response(ServiceSerializer(services, many=True).data)

    serializer = ServiceSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    # The business always comes from the login, never from the request body.
    serializer.save(business=business)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['GET', 'PATCH', 'DELETE'])
@permission_classes([IsBusinessOwner])
def service_detail(request, pk):
    # Filtering on business means another business's service is a 404, not a 403.
    service = get_object_or_404(Service, pk=pk, business=request.user.business)

    if request.method == 'GET':
        return Response(ServiceSerializer(service).data)

    if request.method == 'PATCH':
        serializer = ServiceSerializer(service, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    # DELETE: old bookings point at the service, so hide it instead of deleting it.
    if service.bookings.exists():
        service.is_active = False
        service.save(update_fields=['is_active'])
    else:
        service.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)
