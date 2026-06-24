from rest_framework import serializers
from apps.carriers.models import CarrierType

class CarrierTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = CarrierType
        fields = ['id', 'title', 'description', 'is_active', 'created_at']
        read_only_fields = ['id', 'created_at']
        extra_kwargs = {
            'title': {'required': True},
            'description': {'required': False, 'allow_blank': True},
            'is_active': {'required': False},
        }

    def validate_title(self, value):
        """Ensure title is unique."""
        if CarrierType.objects.filter(title=value).exclude(id=self.instance.id if self.instance else None).exists():
            raise serializers.ValidationError("نوع باربری با این عنوان قبلاً وجود دارد.")
        return value