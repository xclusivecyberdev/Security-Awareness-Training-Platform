"""
Custom permissions for organization management.
"""
from rest_framework import permissions


class IsOrganizationAdmin(permissions.BasePermission):
    """
    Permission to check if user is admin of their organization.
    """

    def has_permission(self, request, view):
        """Check if user has admin role."""
        return request.user and request.user.is_authenticated and request.user.is_admin

    def has_object_permission(self, request, view, obj):
        """Check if user belongs to the organization."""
        if request.user.is_superuser:
            return True

        if hasattr(obj, 'organization'):
            return request.user.organization == obj.organization

        return request.user.organization == obj
