from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from accounts.permissions import IsBusinessOwner

from .models import DepositPolicy
from .serializers import DepositPolicySerializer


@api_view(['GET', 'PATCH'])
@permission_classes([IsBusinessOwner])
def policy_detail(request):
    # One policy per business, so there is no id in the URL: the login decides whose it is.
    policy, _ = DepositPolicy.objects.get_or_create(business=request.user.business)
    if request.method == 'GET':
        return Response(DepositPolicySerializer(policy).data)

    # Changes only affect new bookings: old ones keep their policy_snapshot.
    serializer = DepositPolicySerializer(policy, data=request.data, partial=True)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data)
