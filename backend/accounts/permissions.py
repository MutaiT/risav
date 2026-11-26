from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsBusinessOwner(BasePermission):
    """Logged in and linked to a business. Staff may read; only owners may change things.

    Platform admins have no business, so they get 403 here and use /admin/ instead.
    """

    message = 'Only the business owner can do this.'

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated and user.business_id):
            return False
        if request.method in SAFE_METHODS:
            return True
        return user.role == 'owner'


class IsBusinessMember(BasePermission):
    """Owner or staff of a business. Used for day-to-day booking work."""

    message = 'This account is not linked to a business.'

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.business_id)
