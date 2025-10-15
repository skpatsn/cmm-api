from rest_framework import permissions

class IsHOOrMgmt(permissions.BasePermission):
    """
    Custom permission that allows only HO or MGMT role users.
    Assumes your User model has a 'role' field with values 'HO' or 'MGMT'.
    """

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        return getattr(user, "role", "").upper() in ["HO", "MGMT"]
