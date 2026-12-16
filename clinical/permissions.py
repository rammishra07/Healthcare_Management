from rest_framework.permissions import BasePermission


class IsPatientOwner(BasePermission):
    """Allow access only to the user who created the patient record."""

    def has_object_permission(self, request, view, obj):
        return obj.created_by_id == request.user.id
