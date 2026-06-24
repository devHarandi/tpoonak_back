from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import BasePermission
from apps.accounts.models import Address

class IsAuthenticatedUser(BasePermission):
    """Permission for authenticated users (regular users without specific roles)."""
    def has_permission(self, request, view):
        return request.user.is_authenticated

class IsPackageCollector(BasePermission):
    """Permission for users with the 'Collector' role."""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.profile.roles.filter(name='Collector').exists()

class IsSystemAdmin(BasePermission):
    """Permission for users with the 'Admin' role."""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.profile.roles.filter(name='Admin').exists()

class IsAddressOwner(BasePermission):
    """Permission to allow only the owner of an address to access or modify it."""
    def has_permission(self, request, view):
        # Allow authenticated users to create addresses
        if request.method == 'POST':
            return request.user.is_authenticated
        # For other methods (GET, PATCH, DELETE), check object-level permission
        return True

    def has_object_permission(self, request, view, obj):
        # Ensure the user owns the address
        return obj.user == request.user


class IsOrderOwnerOrCollectorOrAdmin(BasePermission):
    """Permission for order owner, Collector, or Admin with specific conditions."""

    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            raise PermissionDenied("شما اجازه انجام این دستور را ندارید.")
        return True

    def has_object_permission(self, request, view, obj):
        # ادمین می‌تواند هر تغییری در وضعیت سفارش ایجاد کند
        if IsSystemAdmin().has_permission(request, view):
            return True

        # Collector می‌تواند به‌روزرسانی‌های خاص خود را انجام دهد (بر اساس منطق موجود)
        if IsPackageCollector().has_permission(request, view):
            return True

        # صاحب سفارش فقط در صورتی که وضعیت pending باشد، می‌تواند آن را لغو کند
        if obj.user == request.user:
            if request.method == 'PATCH' and request.data.get('status') == 'canceled':
                if obj.status == 'pending':
                    return True
                else:
                    raise PermissionDenied("فقط سفارش‌های در حال انتظار (pending) قابل لغو هستند.")
            raise PermissionDenied("شما فقط می‌توانید سفارش‌های در حال انتظار را لغو کنید.")

        raise PermissionDenied("شما اجازه انجام این دستور را ندارید.")