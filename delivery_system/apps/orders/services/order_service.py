from django.db import transaction
from django.conf import settings
from rest_framework.exceptions import ValidationError
from django.core.exceptions import ObjectDoesNotExist

from apps.accounts.services.user_service import UserService
from apps.orders.models import Order, OrderPackage, OrderImage, VehicleType
from apps.accounts.models import Address
from apps.carriers.models import CarrierType
from apps.packages.models import Package
from apps.accounts.services.wallet_service import WalletService
from typing import List
import logging

from utils.kavenegar_service import KavenegarService, SmsDeliveryError

logger = logging.getLogger(__name__)
from django.utils import timezone


class OrderService:
    """Service for managing orders."""

    # تنها پیامک‌هایی که به «مشتری» ارسال می‌شوند. هر چیزی که اینجا نباشد ارسال نمی‌شود.
    #   collected              -> حمل‌کننده درخواست را تأیید کرد
    #   transferred_to_tipax   -> مرسوله تحویل شعبه شد و در حال ثبت است
    # (پیامک «ثبت سفارش» و «تحویل به نمایندگی» عمداً حذف شده‌اند.)
    CUSTOMER_SMS_TEMPLATES = {
        'collected': settings.KAVENEGAR_ACCEPT_ORDER_TEMPLATE,
        'transferred_to_tipax': settings.KAVENEGAR_COMPLETED_ORDER_TEMPLATE,
    }

    @transaction.atomic
    def create_order(self, user, data: dict) -> Order:
        try:
            carrier_type_text = data.get('carrier_type_text', '')
            carrier_type = data.get('carrier_type')
            vehicle_type = data.get('vehicle_type')
            address = data.get('address')
            is_same_day_delivery = data.get('is_same_day_delivery', False)
            is_in_person_pickup = data.get('is_in_person_pickup', False)
            description = data.get('description', '')
            packages_data = data.get('packages', [])
            total_amount = data.get('total_amount')  # از سریالایزر

            # Validate inputs
            if not carrier_type:
                raise ValidationError("نوع باربری الزامی است.")
            if not vehicle_type:
                raise ValidationError("نوع ناوگان الزامی است.")
            if not address and not is_in_person_pickup:
                raise ValidationError("آدرس الزامی است، مگر اینکه مراجعه حضوری انتخاب شده باشد.")
            if not packages_data:
                raise ValidationError("حداقل یک بسته الزامی است.")

            order = Order.objects.create(
                user=user,
                carrier_type=carrier_type,
                vehicle_type=vehicle_type,
                address=address,
                is_same_day_delivery=is_same_day_delivery,
                is_in_person_pickup=is_in_person_pickup,
                description=description,
                total_amount=total_amount,
                status='pending',
                payment_status='unpaid' if total_amount > 0 else 'paid',  # اگر تیپاکس باشد، پرداخت لازم نیست
                carrier_type_text=carrier_type_text
            )

            for package_data in packages_data:
                package = package_data.get('package')
                quantity = package_data.get('quantity')
                packaging_quantity = package_data.get('packaging_quantity', 0)
                if not package:
                    raise ValidationError(f"بسته نامعتبر است.")
                if packaging_quantity > quantity:
                    raise ValidationError(
                        f"تعداد بسته‌بندی ({packaging_quantity}) نمی‌تواند بیشتر از تعداد بسته ({quantity}) باشد.")
                OrderPackage.objects.create(
                    order=order,
                    package=package,
                    quantity=quantity,
                    packaging_quantity=packaging_quantity
                )

            return order
        except Exception as e:
            raise ValidationError(f"خطا در ثبت سفارش: {str(e)}")

    def get_user_orders(self, user) -> List[Order]:
        """Retrieve all orders for the given user, ordered by newest first."""
        return Order.objects.filter(user=user).select_related('carrier_type', 'vehicle_type', 'address',
                                                              'carrier').prefetch_related(
            'packages__package').order_by('-created_at')

    def get_all_orders(self, status=None, date=None, today=False, include_images=True) -> List[Order]:
        queryset = Order.objects.all().select_related(
            'carrier_type', 'vehicle_type', 'address', 'user', 'carrier'
        ).prefetch_related('packages__package').order_by('-created_at')

        if include_images:
            queryset = queryset.prefetch_related('images')

        if status:
            valid_statuses = [choice[0] for choice in Order._meta.get_field('status').choices]
            if status not in valid_statuses:
                raise ValidationError(f"وضعیت نامعتبر است. وضعیت‌های معتبر: {valid_statuses}")
            queryset = queryset.filter(status=status)

        if date:
            queryset = queryset.filter(created_at__date=date)
        elif today:
            queryset = queryset.filter(created_at__date=timezone.now().date())

        return queryset

    def get_all_orders_carrier(self, status=None, today=None) -> List[Order]:
        """Retrieve all orders with optional status and today filters, ordered by newest first."""
        queryset = Order.objects.all().select_related('carrier_type', 'vehicle_type', 'address', 'user',
                                                      'carrier').prefetch_related(
            'packages__package', 'images').order_by('-created_at')

        if status:
            valid_statuses = [choice[0] for choice in Order._meta.get_field('status').choices]
            if status not in valid_statuses:
                raise ValidationError(f"وضعیت نامعتبر است. وضعیت‌های معتبر: {valid_statuses}")
            queryset = queryset.filter(status=status)

        if today:
            today_date = timezone.now().date()
            queryset = queryset.filter(created_at__date=today_date)

        # queryset = queryset[:300]
        return queryset

    def get_order_detail(self, order_id: int) -> Order:
        """Retrieve details of a specific order."""
        try:
            return Order.objects.select_related('carrier_type', 'vehicle_type', 'address', 'user',
                                                'carrier').prefetch_related('packages__package').get(id=order_id)
        except Order.DoesNotExist:
            raise ObjectDoesNotExist("سفارش با این آیدی یافت نشد.")

    def send_sms_to_collectors_after_order(self, order) -> None:
        """
        ارسال پیامک به کاربران با نقش Collector پس از ثبت سفارش.

        :param order: شیء سفارش که شامل اطلاعات سفارش و شماره آن است
        """
        try:
            # ایجاد نمونه‌ای از UserService
            user_service = UserService()
            # دریافت لیست کاربران با نقش Collector
            profiles = user_service.get_users_with_collector_role()

            if not profiles:
                print("No users to send SMS to.")
                logger.warning("No users with 'Collector' role to send SMS.")
                return

            kavenegar_service = KavenegarService()

            # ارسال پیامک به هر کاربر
            for profile in profiles:
                user = profile.user
                try:
                    kavenegar_service.send_sms(
                        receptor=user.mobile,
                        template=settings.KAVENEGAR_NEW_ORDER_TEMPLATE,
                        token=f"{order.id}",
                        sms_type="sms"
                    )
                    print(f"SMS sent to User: {user.mobile}, Name: {profile.first_name} {profile.last_name}")
                except Exception as e:
                    print(f"Failed to send SMS to {user.mobile}: {str(e)}")
                    logger.error(f"Failed to send SMS to {user.mobile}: {str(e)}")

        except Exception as e:
            print(f"Error in send_sms_to_collectors_after_order: {str(e)}")
            logger.error(f"Error in send_sms_to_collectors_after_order: {str(e)}")

    @transaction.atomic
    def update_order_status(self, order_id: int, user, status: str) -> Order:
        """Update the status of an order and assign carrier if status is 'collected'."""
        try:
            order = Order.objects.get(id=order_id)
            # اگه وضعیت به 'collected' تغییر کنه، کاربر رو به‌عنوان carrier تخصیص بده
            if status == 'collected':
                is_collector = user.profile.roles.filter(name='Collector').exists()
                is_operations = user.profile.roles.filter(name__in=['Admin', 'Operator']).exists()
                if not is_collector and not is_operations:
                    raise ValidationError(
                        "فقط کاربران با نقش Collector می‌توانند سفارش را به حالت تأیید جمع‌آوری تغییر دهند.")
                # Collector خودش سفارش را می‌پذیرد؛ اپراتور فقط سفارش دارای
                # جمع‌آوری‌کننده را تأیید می‌کند و مالک آن را تغییر نمی‌دهد.
                if is_collector:
                    order.carrier = user
                elif not order.carrier_id:
                    raise ValidationError(
                        "برای تأیید جمع‌آوری باید ابتدا یک جمع‌آوری‌کننده انتخاب شود.")
                order.collected_at = timezone.now()
            order.status = status
            order.save()

            template = self.CUSTOMER_SMS_TEMPLATES.get(status)
            if template:
                try:
                    KavenegarService().send_sms(
                        receptor=order.user.mobile,
                        template=template,
                        token=f"{order.id}",
                        sms_type="sms"
                    )
                except SmsDeliveryError as exc:
                    # خطای پیامک نباید تأیید جمع‌آوری یا انتقال مرسوله را rollback کند.
                    logger.error(
                        'Customer SMS failed: order=%s status=%s error=%s',
                        order.id, status, exc
                    )

            return order
        except Order.DoesNotExist:
            raise ObjectDoesNotExist("سفارش با این آیدی یافت نشد.")

    @transaction.atomic
    def add_images_to_order(self, order_id: int, user, images: List) -> Order:
        """Add multiple images to an order."""
        try:
            order = Order.objects.get(id=order_id)
            for image in images:
                OrderImage.objects.create(
                    order=order,
                    image=image,
                    uploaded_by=user
                )
            return order
        except Order.DoesNotExist:
            raise ObjectDoesNotExist("سفارش با این آیدی یافت نشد.")

    @transaction.atomic
    def save_setting(self, order_id: int, user, images: List) -> Order:
        """Add multiple images to an order."""
        try:
            order = Order.objects.get(id=order_id)
            for image in images:
                OrderImage.objects.create(
                    order=order,
                    image=image,
                    uploaded_by=user
                )
            return order
        except Order.DoesNotExist:
            raise ObjectDoesNotExist("سفارش با این آیدی یافت نشد.")
