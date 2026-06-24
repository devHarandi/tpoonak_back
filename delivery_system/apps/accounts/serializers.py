from rest_framework import serializers
from apps.accounts.models import WalletBalance, Transaction, CustomUser, Profile, Role, Address
from apps.orders.models import Order, OrderPackage, OrderImage
from apps.carriers.models import CarrierType
from apps.packages.models import Package
from apps.accounts.models import Address

class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ['id', 'name']


class ProfileSerializer(serializers.ModelSerializer):
    roles = RoleSerializer(many=True, read_only=True)

    class Meta:
        model = Profile
        fields = ['first_name', 'last_name', 'mobile', 'verified_phone', 'roles','created_at']
        extra_kwargs = {
            'first_name': {'required': False, 'allow_blank': True},
            'last_name': {'required': False, 'allow_blank': True},
            'mobile': {'required': False},
            'verified_phone': {'required': False},
        }


class UserSerializer(serializers.ModelSerializer):
    profile = ProfileSerializer(required=False)

    class Meta:
        model = CustomUser
        fields = ['id', 'mobile', 'profile']

    def update(self, instance, validated_data):
        """آپدیت کاربر و پروفایل مرتبط."""
        profile_data = validated_data.pop('profile', None)
        if profile_data is None:
            # اگه profile توی داده‌ها نبود، داده‌های سطح بالا (مثل first_name, last_name) رو به profile_data منتقل کن
            profile_data = {
                'first_name': validated_data.pop('first_name', None),
                'last_name': validated_data.pop('last_name', None),
            }
            # فقط فیلدهای غیر None رو نگه دار
            profile_data = {k: v for k, v in profile_data.items() if v is not None}

        profile = instance.profile

        # آپدیت فیلدهای پروفایل
        for attr, value in profile_data.items():
            setattr(profile, attr, value)
        profile.save()

        # آپدیت فیلدهای CustomUser (اگه چیزی باقی مونده باشه)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        return instance

class CreateUserSerializer(serializers.Serializer):
    mobile = serializers.CharField(max_length=15, required=True)
    first_name = serializers.CharField(max_length=100, required=False, allow_blank=True)
    last_name = serializers.CharField(max_length=100, required=False, allow_blank=True)
    role_ids = serializers.ListField(
        child=serializers.PrimaryKeyRelatedField(queryset=Role.objects.all()),
        required=False,
        allow_empty=True
    )

    def validate_mobile(self, value):
        if not value.startswith('09') or len(value) != 11:
            raise serializers.ValidationError("شماره موبایل باید 11 رقم باشد و با 09 شروع شود.")
        if CustomUser.objects.filter(mobile=value).exists():
            raise serializers.ValidationError("کاربر با این شماره موبایل قبلاً ثبت شده است.")
        return value

class RemoveRoleSerializer(serializers.Serializer):
    user_id = serializers.PrimaryKeyRelatedField(queryset=CustomUser.objects.all())
    role_id = serializers.PrimaryKeyRelatedField(queryset=Role.objects.all())

class AssignRoleSerializer(serializers.Serializer):
    user_id = serializers.PrimaryKeyRelatedField(queryset=CustomUser.objects.all())
    role_id = serializers.PrimaryKeyRelatedField(queryset=Role.objects.all())

    def validate(self, data):
        user = data['user_id']
        role = data['role_id']
        try:
            profile = Profile.objects.get(user=user)
            if profile.roles.filter(id=role.id).exists():
                raise serializers.ValidationError(f"کاربر قبلاً نقش {role.name} را دارد.")
        except Profile.DoesNotExist:
            raise serializers.ValidationError("پروفایل کاربر یافت نشد.")
        return data

class UserWithBalanceSerializer(serializers.ModelSerializer):
    profile = ProfileSerializer(read_only=True)
    balances = serializers.SerializerMethodField()

    class Meta:
        model = CustomUser
        fields = ['id', 'mobile', 'profile', 'balances']

    def get_balances(self, obj):
        role_id = self.context.get('role_id')
        all_roles = Role.objects.all()
        balances = WalletBalance.objects.filter(user=obj).select_related('role')
        balance_dict = {balance.role_id: balance for balance in balances}

        result = []
        for role in all_roles:
            if role_id and str(role.id) != str(role_id):
                continue
            if role.id in balance_dict:
                result.append(WalletBalanceSerializer(balance_dict[role.id]).data)
            else:
                result.append({
                    'role': RoleSerializer(role).data,
                    'balance': '0.00',
                    'updated_at': None
                })
        return result
class WalletBalanceSerializer(serializers.ModelSerializer):
    role = RoleSerializer(read_only=True)
    role_id = serializers.PrimaryKeyRelatedField(
        queryset=Role.objects.all(), source='role', write_only=True
    )

    class Meta:
        model = WalletBalance
        fields = ['id', 'user', 'role', 'role_id', 'balance', 'updated_at']
        read_only_fields = ['id', 'user', 'balance', 'updated_at']


class TransactionSerializer(serializers.ModelSerializer):
    wallet_balance = WalletBalanceSerializer(read_only=True)

    class Meta:
        model = Transaction
        fields = ['id', 'wallet_balance', 'amount', 'transaction_type', 'description', 'created_at']
        read_only_fields = ['id', 'wallet_balance', 'created_at']

class SettlementSerializer(serializers.Serializer):
    user_id = serializers.PrimaryKeyRelatedField(queryset=CustomUser.objects.all())
    role_id = serializers.PrimaryKeyRelatedField(queryset=Role.objects.all())
    amount = serializers.DecimalField(max_digits=15, decimal_places=2)
    description = serializers.CharField(max_length=255, required=False, allow_blank=True)


class SendCodeSerializer(serializers.Serializer):
    mobile = serializers.CharField(max_length=15)

    def validate_mobile(self, value):
        if not value.startswith('09') or len(value) != 11:
            raise serializers.ValidationError("شماره موبایل باید 11 رقم باشد و با 09 شروع شود.")
        return value


class VerifyCodeSerializer(serializers.Serializer):
    mobile = serializers.CharField(max_length=15)
    code = serializers.CharField(max_length=6)

    def validate_mobile(self, value):
        if not value.startswith('09') or len(value) != 11:
            raise serializers.ValidationError("شماره موبایل باید 11 رقم باشد و با 09 شروع شود.")
        return value


class ProfileCompletionSerializer(serializers.Serializer):
    is_profile_completed = serializers.BooleanField()


class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = ['id', 'name', 'address','alley','plate', 'latitude', 'longitude', 'is_default', 'created_at']
        read_only_fields = ['id', 'created_at', 'user']
        extra_kwargs = {
            'name': {'required': True},
            'address': {'required': True},
            'alley': {'required': True},
            'plate': {'required': True},
            'latitude': {'required': True},
            'longitude': {'required': True},
            'is_default': {'required': False},
        }


class AddressWithUserSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Address
        fields = ['id', 'name', 'address', 'latitude', 'longitude', 'is_default', 'created_at', 'user']
        read_only_fields = ['id', 'created_at', 'user']