from django.db import transaction
from apps.accounts.models import Address, CustomUser
from rest_framework.exceptions import ValidationError
from django.core.exceptions import PermissionDenied
from typing import List

class AddressService:
    """Service for managing user addresses."""

    @transaction.atomic
    def create_address(self, user: CustomUser, name: str, address: str,alley: str,
                       plate: str, latitude: float, longitude: float,
                       is_default: bool = False) -> Address:
        """Create a new address for the user."""
        try:
            if is_default:
                # Set other addresses to non-default
                Address.objects.filter(user=user, is_default=True).update(is_default=False)

            new_address = Address.objects.create(
                user=user,
                name=name,
                address=address,
                alley=alley,
                plate=plate,
                latitude=latitude,
                longitude=longitude,
                is_default=is_default
            )
            return new_address
        except Exception as e:
            raise ValidationError(f"Error creating address: {str(e)}")

    def update_address(self, user: CustomUser, address_id: int, address_data: dict) -> Address:
        """Update an existing address."""
        try:
            address = Address.objects.get(id=address_id, user=user)
            if address_data.get('is_default', False):
                # Set other addresses to non-default
                Address.objects.filter(user=user, is_default=True).exclude(id=address_id).update(is_default=False)

            for attr, value in address_data.items():
                if hasattr(address, attr):
                    setattr(address, attr, value)
                else:
                    raise ValidationError(f"Field {attr} is not valid for address.")
            address.save()
            return address
        except Address.DoesNotExist:
            raise ValidationError("Address not found or you don't have permission to update it.")

    def delete_address(self, user: CustomUser, address_id: int) -> None:
        """Delete an address."""
        try:
            address = Address.objects.get(id=address_id, user=user)
            address.delete()
        except Address.DoesNotExist:
            raise ValidationError("Address not found or you don't have permission to delete it.")

    def get_user_addresses(self, user: CustomUser) -> List[Address]:
        """Retrieve all addresses for the authenticated user."""
        if not user.is_authenticated:
            raise PermissionDenied("User must be authenticated.")
        return Address.objects.filter(user=user)

    def get_all_addresses_with_user_data(self, user: CustomUser) -> List[Address]:
        """Retrieve all addresses with user data, accessible only to admins."""
        if not user.is_authenticated or not user.profile.roles.filter(name='Admin').exists():
            raise PermissionDenied("Only admins can access this data.")
        return Address.objects.select_related('user').all()