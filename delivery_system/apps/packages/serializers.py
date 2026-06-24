from rest_framework import serializers
from .models import Package

class PackageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Package
        fields = ['id', 'name', 'price','packaging_price', 'width', 'height', 'length', 'is_active', 'created_at']
        read_only_fields = ['id', 'created_at']
        extra_kwargs = {
            'name': {'required': True},
            'price': {'required': True},
            'packaging_price': {'required': True},
            'width': {'required': False},
            'height': {'required': False},
            'length': {'required': False},
            'is_active': {'required': False},
        }