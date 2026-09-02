from rest_framework import serializers
from rest_framework.fields import SerializerMethodField
from rest_framework.serializers import ModelSerializer

from apps.orders.models import Order, OrderPackage, OrderImage, VehicleType,SystemSettings
from apps.carriers.models import CarrierType
from apps.packages.models import Package
from apps.accounts.models import Address, CustomUser, Role
from apps.accounts.serializers import UserSerializer, CarrierPublicSerializer
from decimal import Decimal
import logging

logger = logging.getLogger(__name__)


class OrderPackageSerializer(serializers.ModelSerializer):
    package_id = serializers.PrimaryKeyRelatedField(
        queryset=Package.objects.all(),
        source='package',
        error_messages={'does_not_exist': 'بسته با این آیدی وجود ندارد.'}
    )
    package_name = serializers.CharField(source='package.name', read_only=True)

    class Meta:
        model = OrderPackage
        fields = ['package_id', 'package_name', 'quantity', 'packaging_quantity']

    def validate(self, data):
        quantity = data.get('quantity')
        packaging_quantity = data.get('packaging_quantity', 0)
        if packaging_quantity > quantity:
            raise serializers.ValidationError({
                'packaging_quantity': 'تعداد بسته‌بندی نمی‌تواند بیشتر از تعداد بسته باشد.'
            })
        if quantity < 1:
            raise serializers.ValidationError({
                'quantity': 'تعداد بسته باید حداقل ۱ باشد.'
            })
        return data


class OrderImageSerializer(serializers.ModelSerializer):
    image = serializers.ImageField()

    class Meta:
        model = OrderImage
        fields = ['image']
        read_only_fields = ['uploaded_by', 'created_at']


class OrderStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(
        choices=[
            ('pending', 'در انتظار'),
            ('collected', 'تأیید جمع‌آوری'),
            ('transferred_to_tipax', 'تحویل به پکرو'),
            ('delivered', 'تحویل به شرکت'),
            ('canceled', 'لغو شده')
        ],
        required=True
    )

    def validate_status(self, value):
        order = self.context.get('order')
        if not order:
            raise serializers.ValidationError("سفارش مشخص نشده است.")

        current_status = order.status
        allowed_transitions = {
            'pending': ['collected', 'canceled'],  # اجازه لغو از pending
            'collected': ['transferred_to_tipax'],
            'transferred_to_tipax': ['delivered'],
            'delivered': [],
            'canceled': []
        }

        if value not in allowed_transitions.get(current_status, []):
            raise serializers.ValidationError(f"نمی‌توان وضعیت را از '{current_status}' به '{value}' تغییر داد.")
        return value


class OrderManagementSerializer(serializers.Serializer):
    """Payload محدود و مشخص برای تغییرات عملیاتی سفارش."""

    status = serializers.ChoiceField(
        choices=[
            ('pending', 'در انتظار'),
            ('collected', 'تأیید جمع‌آوری'),
            ('transferred_to_tipax', 'تحویل به پکرو'),
            ('delivered', 'تحویل به شرکت'),
            ('canceled', 'لغو شده'),
        ],
        required=False,
    )
    carrier_id = serializers.PrimaryKeyRelatedField(
        queryset=CustomUser.objects.filter(profile__roles__name='Collector'),
        source='carrier',
        required=False,
        allow_null=True,
    )

    def validate(self, attrs):
        order = self.context.get('order')
        if not order:
            raise serializers.ValidationError('سفارش مشخص نشده است.')
        if not attrs:
            raise serializers.ValidationError('حداقل یک تغییر برای سفارش وارد کنید.')

        if 'status' in attrs:
            status_serializer = OrderStatusSerializer(
                data={'status': attrs['status']},
                context={'order': order},
            )
            if not status_serializer.is_valid():
                raise serializers.ValidationError(status_serializer.errors)

        if attrs.get('status') == 'collected' and attrs.get('carrier') is None and order.carrier_id is None:
            raise serializers.ValidationError({
                'carrier_id': 'برای تأیید جمع‌آوری، ابتدا جمع‌آوری‌کننده را انتخاب کنید.'
            })
        return attrs


class OrderSerializer(serializers.ModelSerializer):
    packages = OrderPackageSerializer(many=True, required=False)
    images = OrderImageSerializer(many=True, read_only=True)
    carrier_type_id = serializers.PrimaryKeyRelatedField(
        queryset=CarrierType.objects.filter(is_active=True),
        source='carrier_type',
        error_messages={'does_not_exist': 'نوع باربری با این آیدی وجود ندارد یا غیرفعال است.'},
        write_only=True,
        required=False
    )
    vehicle_type_id = serializers.PrimaryKeyRelatedField(
        queryset=VehicleType.objects.all(),
        source='vehicle_type',
        error_messages={'does_not_exist': 'نوع ناوگان با این آیدی وجود ندارد.'},
        write_only=True,
        required=True
    )
    address_id = serializers.PrimaryKeyRelatedField(
        queryset=Address.objects.all(),
        source='address',
        error_messages={'does_not_exist': 'آدرس با این آیدی وجود ندارد.'},
        write_only=True,
        required=False
    )
    carrier_id = serializers.PrimaryKeyRelatedField(
        queryset=CustomUser.objects.filter(profile__roles__name='Collector'),
        source='carrier',
        error_messages={'does_not_exist': 'کاربر با این آیدی وجود ندارد یا نقش Collector ندارد.'},
        required=False,
        allow_null=True,
        write_only=True
    )
    status = serializers.ChoiceField(
        choices=[
            ('pending', 'در انتظار'),
            ('collected', 'تأیید جمع‌آوری'),
            ('transferred_to_tipax', 'تحویل به پکرو'),
            ('delivered', 'تحویل به شرکت'),
            ('canceled', 'لغو شده')
        ],
        required=False
    )
    carrier_type_title = serializers.CharField(source='carrier_type.title', read_only=True)
    vehicle_type_name = serializers.CharField(source='vehicle_type.name', read_only=True)
    address_details = serializers.CharField(source='address.address', read_only=True)
    address_alley = serializers.CharField(source='address.alley', read_only=True)
    address_plate = serializers.CharField(source='address.plate', read_only=True)
    user_mobile = serializers.CharField(source='user.mobile', read_only=True)
    user_first_name = serializers.CharField(source='user.profile.first_name', read_only=True, default='')
    user_last_name = serializers.CharField(source='user.profile.last_name', read_only=True, default='')
    user_company_name = serializers.CharField(source='user.profile.company_name', read_only=True, default='')
    total_quantity = serializers.SerializerMethodField()
    carrier = serializers.SerializerMethodField()
    total_amount = serializers.DecimalField(max_digits=15, decimal_places=2, read_only=True)
    carrier_type_text = serializers.CharField(max_length=255, required=False, allow_blank=True, write_only=True)
    carrier_type_text_display = serializers.CharField(source='carrier_type_text', read_only=True)
    is_in_person_pickup = serializers.BooleanField(default=False)
    collected_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'user', 'user_mobile', 'user_first_name', 'user_last_name', 'carrier_type_id',
            'carrier_type_title', 'vehicle_type_id', 'vehicle_type_name', 'address_id', 'address_details',
            'address_alley','address_plate',
            'is_same_day_delivery', 'is_in_person_pickup', 'status', 'payment_status', 'description',
            'packages', 'carrier', 'carrier_id', 'images', 'total_amount', 'created_at', 'updated_at',
            'collected_at','carrier_type_text', 'carrier_type_text_display',
            'user_company_name', 'total_quantity'
        ]
        read_only_fields = ['id', 'user', 'payment_status', 'created_at', 'updated_at', 'carrier_type_text_display']

    def get_total_quantity(self, obj) -> int:
        """مجموع تعداد بسته‌های سفارش — برای نمایش در کارت درخواستِ حمل‌کننده."""
        return sum(p.quantity or 0 for p in obj.packages.all())

    def get_carrier(self, obj):
        """اطلاعات جمع‌آورنده.

        شماره‌ی موبایل جمع‌آورنده فقط برای خودِ جمع‌آورنده‌ها و ادمین برگردانده می‌شود.
        مشتری هرگز آن را نمی‌بیند — این تصمیم اینجا (سمت سرور) گرفته می‌شود،
        نه با پنهان کردن در رابط کاربری.
        """
        if not obj.carrier:
            return None

        request = self.context.get('request')
        user = getattr(request, 'user', None)
        can_see_contact = False
        if user is not None and getattr(user, 'is_authenticated', False):
            can_see_contact = user.profile.roles.filter(name__in=['Collector', 'Admin', 'Operator']).exists()

        if not can_see_contact:
            return CarrierPublicSerializer(obj.carrier, context=self.context).data
        return UserSerializer(obj.carrier, context=self.context).data

    def validate(self, data):
        try:
            user = self.instance.user if self.instance else self.context['request'].user
            address = data.get('address')
            is_in_person_pickup = data.get('is_in_person_pickup', False)

            # Validate address based on is_in_person_pickup
            if not is_in_person_pickup and not address:
                raise serializers.ValidationError('آدرس الزامی است، مگر اینکه مراجعه حضوری انتخاب شده باشد.')
            if address and address.user != user:
                raise serializers.ValidationError('این آدرس متعلق به کاربر سفارش نیست.')

            # Validate vehicle_type
            vehicle_type = data.get('vehicle_type')
            if not vehicle_type:
                raise serializers.ValidationError('نوع ناوگان الزامی است.')

            status = data.get('status')
            if status and not self.context['request'].user.profile.roles.filter(name='Admin').exists():
                status_serializer = OrderStatusSerializer(data={'status': status}, context={'order': self.instance})
                if not status_serializer.is_valid():
                    raise serializers.ValidationError(status_serializer.errors['status'])

            carrier = data.get('carrier')
            if carrier and not carrier.profile.roles.filter(name='Collector').exists():
                raise serializers.ValidationError('کاربر انتخاب‌شده باید نقش Collector داشته باشد.')

            total_amount = None
            if 'packages' in data and data['packages']:
                total_amount = Decimal('0.00')
                for package_data in data.get('packages', []):
                    package = package_data.get('package')
                    quantity = package_data.get('quantity')
                    packaging_quantity = package_data.get('packaging_quantity', 0)

                    # اعتبارسنجی price و packaging_price
                    if package.price is None or package.packaging_price is None:
                        raise serializers.ValidationError({
                            'packages': f'بسته با شناسه {package.id} دارای قیمت یا قیمت بسته‌بندی نامعتبر است.'
                        })

                    total_amount += (package.price * quantity) + (package.packaging_price * packaging_quantity)


            if total_amount is not None:
                data['total_amount'] = total_amount

            return data
        except Exception as e:
            logger.error(f"Error validating OrderSerializer: {str(e)}")
            raise serializers.ValidationError(str(e))

    def create(self, validated_data):
        try:
            packages_data = validated_data.pop('packages')
            total_amount = validated_data.pop('total_amount')
            validated_data.pop('status', None)  # status در ایجاد سفارش استفاده نمی‌شه
            validated_data.pop('carrier', None)  # carrier در ایجاد سفارش استفاده نمی‌شه
            order = Order.objects.create(total_amount=total_amount, **validated_data)
            for package_data in packages_data:
                OrderPackage.objects.create(order=order, **package_data)
            logger.info(f"Order created with id {order.id}")
            return order
        except Exception as e:
            logger.error(f"Error creating order: {str(e)}")
            raise serializers.ValidationError(str(e))


class OrderListSerializer(OrderSerializer):
    """Compact serializer for large admin/operations order lists.

    The full serializer is still used for order details. List screens do not need
    uploaded images or every package row, so omitting them keeps each page small.
    """

    class Meta(OrderSerializer.Meta):
        fields = [
            'id', 'user', 'user_mobile', 'user_first_name', 'user_last_name',
            'user_company_name', 'carrier_type_title', 'vehicle_type_name',
            'address_details', 'address_alley', 'address_plate',
            'is_same_day_delivery', 'is_in_person_pickup', 'status',
            'payment_status', 'carrier', 'total_amount', 'created_at',
            'updated_at', 'collected_at', 'total_quantity',
        ]
        read_only_fields = fields

class VehicleTypeSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()

    class Meta:
        model = VehicleType
        fields = ['id', 'name', 'description', 'image', 'created_at', 'updated_at']

    def get_image(self, obj):
        """Return the URL of the vehicle type image if it exists."""
        if obj.image:
            return self.context['request'].build_absolute_uri(obj.image.url)
        return None

class SystemSettingsSerializer(ModelSerializer):
    image_slide1 = SerializerMethodField()
    image_slide2 = SerializerMethodField()
    image_slide3 = SerializerMethodField()

    class Meta:
        model = SystemSettings
        fields = ['id', 'can_create_order', 'image_slide1', 'image_slide2', 'image_slide3', 'created_at', 'updated_at']

    def get_image_slide1(self, obj):
        """Return the URL of the image_slide1 if it exists."""
        if obj.image_slide1:
            return self.context['request'].build_absolute_uri(obj.image_slide1.url)
        return None

    def get_image_slide2(self, obj):
        """Return the URL of the image_slide2 if it exists."""
        if obj.image_slide2:
            return self.context['request'].build_absolute_uri(obj.image_slide2.url)
        return None

    def get_image_slide3(self, obj):
        """Return the URL of the image_slide3 if it exists."""
        if obj.image_slide3:
            return self.context['request'].build_absolute_uri(obj.image_slide3.url)
        return None

# Serializer for updating can_create_order
class SystemSettingsUpdateSerializer(ModelSerializer):
    class Meta:
        model = SystemSettings
        fields = ['can_create_order']
