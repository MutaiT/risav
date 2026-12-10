from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsBusinessOwner(BasePermission):

    message = 'Only the business owner can do this.'

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated and user.business_id):
            return False
        if request.method in SAFE_METHODS:
            return True
        return user.role == 'owner'


class IsBusinessMember(BasePermission):

    message = 'This account is not linked to a business.'

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.business_id)
