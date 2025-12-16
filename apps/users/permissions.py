from rest_framework import permissions
from django.contrib.auth import get_user_model
from apps.companies.models import Company
from apps.companies.models import OrganizationUserProfile

User = get_user_model()


class IsAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and getattr(request.user, 'role', None) == 'admin')


class IsAuthenticated(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)


class IsCompanyUser(permissions.BasePermission):
    """Allow access to users who belong to a company (company role) or admins."""

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if getattr(user, 'role', None) == 'admin':
            return True
        return getattr(user, 'role', None) == 'company'


class IsCompanyAdminOrReadOnly(permissions.BasePermission):
    """Safe methods allowed to all authenticated; unsafe only for company admin or global admin."""

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if request.method in permissions.SAFE_METHODS:
            return True
        if getattr(user, 'role', None) == 'admin':
            return True
        if getattr(user, 'role', None) == 'company':
            # company-level users allowed to modify their resources
            return True
        return False

    def has_object_permission(self, request, view, obj):
        user = request.user
        if getattr(user, 'role', None) == 'admin':
            return True
        if request.method in permissions.SAFE_METHODS:
            return True
        # company users can modify objects for their company
        if getattr(user, 'role', None) == 'company':
            profile = getattr(user, 'profile', None)
            if not profile or not profile.company:
                return False
            comp = profile.company
            obj_company = getattr(obj, 'company', None)
            if obj_company is not None:
                return obj_company.pk == comp.pk
            # for telemetry etc, check device->company
            if hasattr(obj, 'device'):
                return getattr(getattr(obj, 'device'), 'company', None) and obj.device.company.pk == comp.pk
        return False


class IsAssignedDriverOrCompanyAdmin(permissions.BasePermission):
    """For Task objects: drivers can update when assigned; company users/admins can update company tasks."""

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        user = request.user
        if getattr(user, 'role', None) == 'admin':
            return True
        # company users (belong to same company)
        if getattr(user, 'role', None) == 'company':
            profile = getattr(user, 'profile', None)
            if profile and profile.company and obj.company and profile.company.pk == obj.company.pk:
                return True
        # driver assigned
        if getattr(user, 'role', None) == 'driver':
            return getattr(obj, 'assigned_driver_id', None) == user.pk
        # students read-only
        if getattr(user, 'role', None) == 'student':
            return request.method in permissions.SAFE_METHODS
        return False


class IsNotificationOwnerOrAdmin(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        user = request.user
        if getattr(user, 'role', None) == 'admin':
            return True
        return obj.user_id == user.pk

