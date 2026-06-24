from apps.packages.models import Package
from rest_framework.exceptions import ValidationError
from typing import List

class PackageService:
    """Service for managing packages."""

    def create_package(self, name: str, price: float, packaging_price: float = None, width: float = None, height: float = None, length: float = None, is_active: bool = True) -> Package:
        """Create a new package."""
        try:
            package = Package.objects.create(
                name=name,
                price=price,
                packaging_price=packaging_price,
                width=width,
                height=height,
                length=length,
                is_active=is_active
            )
            return package
        except Exception as e:
            raise ValidationError(f"Error creating package: {str(e)}")

    def get_package(self, package_id: int) -> Package:
        """Retrieve a package by ID."""
        try:
            return Package.objects.get(id=package_id)
        except Package.DoesNotExist:
            raise ValidationError("Package not found.")

    def list_packages(self, is_active: bool = True) -> List[Package]:
        """List all packages, optionally filtered by is_active."""
        return Package.objects.filter(is_active=is_active)

    def update_package(self, package_id: int, package_data: dict) -> Package:
        """Update a package with provided data."""
        try:
            package = Package.objects.get(id=package_id)
            for attr, value in package_data.items():
                if hasattr(package, attr):
                    setattr(package, attr, value)
                else:
                    raise ValidationError(f"Field {attr} is not valid for package.")
            package.save()
            return package
        except Package.DoesNotExist:
            raise ValidationError("Package not found.")

    def delete_package(self, package_id: int) -> None:
        """Delete a package by ID."""
        try:
            package = Package.objects.get(id=package_id)
            package.delete()
        except Package.DoesNotExist:
            raise ValidationError("Package not found.")