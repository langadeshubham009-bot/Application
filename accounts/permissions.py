# accounts/permissions.py
from rest_framework.permissions import BasePermission
from .models import User


class IsAdmin(BasePermission):
    """
    Allows access only to users with ROLE_ADMIN.
    Used to protect Admin-only endpoints like account/plan management.
    """

    message = "Only Admin users can perform this action."

    def has_permission(self, request, view):
        return bool(
            request.user #User must exist
            and request.user.is_authenticated #User must be logged in
            and request.user.role_id == User.ROLE_ADMIN # User’s role_id must be ROLE_ADMIN (which is 1)
        )


class IsCaseWorker(BasePermission):
    """
    Allows access only to users with ROLE_CW.
    """

    message = "Only Case Worker users can perform this action."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role_id == User.ROLE_CW
        )