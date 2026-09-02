from rest_framework import status
from drf_spectacular.utils import extend_schema
from rest_framework.permissions import BasePermission, SAFE_METHODS
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError as DRFValidationError
from rest_framework.response import Response
from utils.kavenegar_service import KavenegarService
from .serializers import (
    OrderSerializer,
    OrderListSerializer,
    OrderStatusSerializer,
    OrderImageSerializer,
    OrderManagementSerializer,
    VehicleTypeSerializer,
    SystemSettingsSerializer,
    SystemSettingsUpdateSerializer,
)
from .services.order_service import OrderService
from django.core.exceptions import ObjectDoesNotExist
from django.db.models import Q
from apps.accounts.permissions import (
    IsAuthenticatedUser,
    IsOperatorOrAdmin,
    IsPackageCollector,
    IsSystemAdmin,
)
from django.core.exceptions import ValidationError
from utils.views import StandardAPIView
from utils.pagination import paginate_queryset, paginated_success_response
from utils.text import digit_search_variants, normalize_digits
from apps.orders.models import Order, VehicleType, SystemSettings
import logging
from datetime import datetime
from django.utils import timezone

from ..accounts.services.user_service import UserService

logger = logging.getLogger(__name__)

class IsCollectorOrAdmin(BasePermission):
    """Permission for collectors and operations staff."""
    def has_permission(self, request, view):
        if not (
            IsPackageCollector().has_permission(request, view) or
            IsOperatorOrAdmin().has_permission(request, view)
        ):
            raise PermissionDenied("شما اجازه انجام این دستور را ندارید.")
        return True

class IsOrderOwnerOrCollectorOrAdmin(BasePermission):
    """خواندن برای صاحب سفارش/Collector/Operator/Admin؛ تغییر برای مشتری محدود است."""
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            raise PermissionDenied("شما اجازه انجام این دستور را ندارید.")
        return True

    def has_object_permission(self, request, view, obj):
        is_collector = IsPackageCollector().has_permission(request, view)
        is_operations = IsOperatorOrAdmin().has_permission(request, view)

        if not (obj.user == request.user or is_collector or is_operations):
            raise PermissionDenied("شما اجازه انجام این دستور را ندارید.")

        # خواندن برای هر سه گروه آزاد است.
        if request.method in SAFE_METHODS:
            return True

        # Collector و تیم عملیات طبق منطق مدیریتی محدودیتی ندارند.
        if is_collector or is_operations:
            return True

        # مشتری فقط اجازه‌ی لغو دارد، آن هم تا وقتی هیچ حمل‌کننده‌ای قبول نکرده است.
        if request.data.get('status') != 'canceled':
            raise PermissionDenied("شما فقط می‌توانید سفارش خود را لغو کنید.")
        if obj.status != 'pending':
            raise PermissionDenied("پس از تأیید جمع‌آوری، امکان لغو سفارش وجود ندارد.")
        return True

class IsCollectorWithStatusPermission(BasePermission):
    """Permission for Collector to update order status."""
    def has_permission(self, request, view):
        if not IsPackageCollector().has_permission(request, view):
            raise PermissionDenied("شما اجازه انجام این دستور را ندارید.")
        return True

    def has_object_permission(self, request, view, obj):
        # Collector می‌تونه هر سفارشی رو به 'collected' تغییر بده
        new_status = request.data.get('status')
        if new_status == 'collected':
            return True
        # اگه سفارش به Collector تخصیص داده شده، می‌تونه وضعیت رو به جز 'pending' تغییر بده
        if obj.carrier == request.user:
            if new_status == 'pending':
                raise PermissionDenied("شما اجازه تغییر وضعیت به 'pending' را ندارید.")
            return True
        # در غیر این صورت، فقط اگه وضعیت 'collected' یا بالاتر باشه، اجازه تغییر داره
        if obj.status not in ['collected', 'transferred_to_tipax', 'delivered']:
            raise PermissionDenied("شما اجازه تغییر وضعیت این سفارش را ندارید.")
        return True

class IsAdminOrCarrierCollector(BasePermission):
    """Permission for operations staff or the assigned collector."""
    def has_permission(self, request, view):
        if not (
            IsOperatorOrAdmin().has_permission(request, view) or
            IsPackageCollector().has_permission(request, view)
        ):
            raise PermissionDenied("شما اجازه انجام این دستور را ندارید.")
        return True

    def has_object_permission(self, request, view, obj):
        # تیم عملیات برای هر سفارشی دسترسی دارد.
        if IsOperatorOrAdmin().has_permission(request, view):
            return True
        # Collectorها فقط برای سفارش‌هایی که carrier خودشون هستن
        if not (IsPackageCollector().has_permission(request, view) and obj.carrier == request.user):
            raise PermissionDenied("شما اجازه انجام این دستور را ندارید.")
        return True



from django.utils import timezone
from rest_framework import status

class OrderCanCreate(StandardAPIView):
    permission_classes = [IsAuthenticatedUser]

    @extend_schema(
        summary="بررسی امکان ثبت سفارش",
        responses={
            200: {"description": "نتیجه بررسی امکان ثبت سفارش."},
            403: {"description": "عدم دسترسی به این عملیات."}
        }
    )
    def get(self, request):
        """
        بررسی می‌کند که آیا امکان ثبت سفارش بر اساس زمان و روز هفته وجود دارد یا خیر.
        در روزهای پنج‌شنبه، ثبت سفارش تا ساعت 14:00 امکان‌پذیر است.
        در سایر روزها، ثبت سفارش تا ساعت 16:00 امکان‌پذیر است.

        Returns:
            Response: پاسخ استاندارد شامل نتیجه بولین و پیام مناسب.
        """
        try:
            current_time = timezone.now()
            current_hour = current_time.time().hour
            current_minute = current_time.time().minute
            is_thursday = current_time.weekday() == 3  # 3 معادل پنج‌شنبه است

            can_create = not (
                is_thursday and (current_hour > 14 or (current_hour == 14 and current_minute >= 1))
            ) and not (
                not is_thursday and (current_hour > 16 or (current_hour == 16 and current_minute >= 1))
            )

            return self.standard_response(
                {"can_create": can_create, "message": "بررسی امکان ثبت سفارش با موفقیت انجام شد."},
                status.HTTP_200_OK
            )
        except Exception as e:
            return self.standard_response(
                {"message": str(e), "data": {}},
                status.HTTP_403_FORBIDDEN
            )


class OrderCreateView(StandardAPIView):
    permission_classes = [IsAuthenticatedUser]

    @extend_schema(
        summary="ایجاد سفارش جدید",
        request=OrderSerializer,
        responses={
            201: {"description": "سفارش با موفقیت ایجاد شد."},
            400: {"description": "خطا در درخواست، پیام خطا در پاسخ."},
            403: {"description": "عدم دسترسی به این عملیات."}
        }
    )
    def post(self, request):
        try:
            # بررسی زمان و روز هفته
            current_time = timezone.now()
            current_hour = current_time.time().hour
            current_minute = current_time.time().minute
            is_thursday = current_time.weekday() == 3  # 3 معادل پنج‌شنبه است (0=دوشنبه، 1=سه‌شنبه، ...)

            if is_thursday:
                if current_hour > 14 or (current_hour == 14 and current_minute >= 1):
                    raise PermissionDenied("ثبت سفارش در روزهای پنج‌شنبه بعد از ساعت 14:00 امکان‌پذیر نیست.")
            else:
                if current_hour > 16 or (current_hour == 16 and current_minute >= 1):
                    raise PermissionDenied("ثبت سفارش از شنبه تا چهارشنبه بعد از ساعت 16:00 امکان‌پذیر نیست.")



            serializer = OrderSerializer(data=request.data, context={'request': request})
            if serializer.is_valid():
                service = OrderService()
                order = service.create_order(user=request.user, data=serializer.validated_data)
                serializer = OrderSerializer(order, context={'request': request})
                # به مشتری در زمان ثبت سفارش پیامکی ارسال نمی‌شود؛
                # سیاست پیامکِ مشتری در OrderService.CUSTOMER_SMS_TEMPLATES متمرکز شده است.
                service.send_sms_to_collectors_after_order(order)

                return self.standard_response(
                    serializer.data,
                    status.HTTP_201_CREATED
                )
            return self.standard_response(
                {"data": serializer.errors, "status": status.HTTP_400_BAD_REQUEST},
                status.HTTP_400_BAD_REQUEST
            )
        except PermissionDenied as e:
            return self.standard_response(
                {"message": str(e), "status": status.HTTP_403_FORBIDDEN},
                status.HTTP_403_FORBIDDEN
            )

class UserOrdersView(StandardAPIView):
    permission_classes = [IsAuthenticatedUser]

    @extend_schema(
        summary="دریافت سفارش‌های کاربر",
        responses={
            200: {"description": "لیست سفارش‌ها با موفقیت دریافت شد."},
            403: {"description": "عدم دسترسی به این عملیات."}
        }
    )
    def get(self, request):
        try:
            service = OrderService()
            orders = service.get_user_orders(request.user)
            serializer = OrderSerializer(orders, many=True, context={'request': request})
            return self.standard_response(
                serializer.data,
                status.HTTP_200_OK
            )
        except PermissionDenied as e:
            return self.standard_response(
                {"message": str(e), "status": status.HTTP_403_FORBIDDEN},
                status.HTTP_403_FORBIDDEN
            )

class AllOrdersView(StandardAPIView):
    permission_classes = [IsCollectorOrAdmin]

    @extend_schema(
        summary="دریافت تمام سفارش‌ها",
        responses={
            200: {"description": "لیست تمام سفارش‌ها با موفقیت دریافت شد."},
            400: {"description": "خطا در درخواست، پیام خطا در پاسخ."},
            403: {"description": "عدم دسترسی به این عملیات."}
        }
    )
    def get(self, request):
            try:
                status_param = request.query_params.get('status')
                is_today_param = request.query_params.get('is_today', '').lower()
                is_today = is_today_param == 'true'
                search = request.query_params.get('search', '').strip()
                pagination_requested = (
                    'page' in request.query_params
                    or 'page_size' in request.query_params
                    or bool(search)
                )

                service = OrderService()
                orders = service.get_all_orders(
                    status=status_param,
                    today=is_today,
                    include_images=not pagination_requested,
                )

                if search:
                    search_filter = Q()
                    for search_term in digit_search_variants(search):
                        search_filter |= (
                            Q(user__mobile__icontains=search_term)
                            | Q(user__profile__mobile__icontains=search_term)
                            | Q(user__profile__first_name__icontains=search_term)
                            | Q(user__profile__last_name__icontains=search_term)
                            | Q(user__profile__company_name__icontains=search_term)
                            | Q(carrier__mobile__icontains=search_term)
                            | Q(carrier__profile__first_name__icontains=search_term)
                            | Q(carrier__profile__last_name__icontains=search_term)
                            | Q(carrier_type__title__icontains=search_term)
                            | Q(vehicle_type__name__icontains=search_term)
                            | Q(address__address__icontains=search_term)
                            | Q(address__alley__icontains=search_term)
                            | Q(address__plate__icontains=search_term)
                            | Q(description__icontains=search_term)
                        )
                    order_id_query = normalize_digits(search.lower().replace('#p-', '').replace('#', ''))
                    if order_id_query.isdigit():
                        search_filter |= Q(id=int(order_id_query))
                    orders = orders.filter(search_filter).distinct()

                page_obj = paginate_queryset(request, orders)
                orders_for_response = page_obj.object_list if page_obj else orders
                serializer_class = OrderListSerializer if page_obj else OrderSerializer
                serializer = serializer_class(orders_for_response, many=True, context={'request': request})
                if page_obj:
                    return paginated_success_response(serializer.data, page_obj)
                return self.standard_response(serializer.data, status.HTTP_200_OK)

            except ValidationError as e:
                return self.standard_response(
                    {"message": str(e)}, status.HTTP_400_BAD_REQUEST
                )
            except PermissionDenied as e:
                return self.standard_response(
                    {"message": str(e)}, status.HTTP_403_FORBIDDEN
                )

class AllOrdersCarrierView(StandardAPIView):
    permission_classes = [IsCollectorOrAdmin]

    @extend_schema(
        summary="دریافت تمام سفارش‌ها",
        responses={
            200: {"description": "لیست تمام سفارش‌ها با موفقیت دریافت شد."},
            400: {"description": "خطا در درخواست، پیام خطا در پاسخ."},
            403: {"description": "عدم دسترسی به این عملیات."}
        }
    )
    def get(self, request):
        try:
            status_param = request.query_params.get('status')
            is_today_param = request.query_params.get('is_today')
            # تبدیل is_today به مقدار بولین
            is_today = is_today_param.lower() == 'true' if is_today_param else None

            service = OrderService()
            orders = service.get_all_orders_carrier(status=status_param, today=is_today)
            serializer = OrderSerializer(orders, many=True, context={'request': request})
            return self.standard_response(
                serializer.data,
                status.HTTP_200_OK
            )
        except ValidationError as e:
            return self.standard_response(
                {"message": str(e), "status": status.HTTP_400_BAD_REQUEST},
                status.HTTP_400_BAD_REQUEST
            )
        except PermissionDenied as e:
            return self.standard_response(
                {"message": str(e), "status": status.HTTP_403_FORBIDDEN},
                status.HTTP_403_FORBIDDEN
            )

class OrderDetailView(StandardAPIView):
    permission_classes = [IsOrderOwnerOrCollectorOrAdmin]

    @extend_schema(
        summary="دریافت جزئیات سفارش",
        responses={
            200: {"description": "جزئیات سفارش با موفقیت دریافت شد."},
            403: {"description": "عدم دسترسی به این عملیات."},
            404: {"description": "سفارش یافت نشد."}
        }
    )
    def get(self, request, order_id):
        try:
            service = OrderService()
            order = service.get_order_detail(order_id)
            self.check_object_permissions(request, order)
            serializer = OrderSerializer(order, context={'request': request})
            return self.standard_response(
                serializer.data,
                status.HTTP_200_OK
            )
        except ObjectDoesNotExist:
            return self.standard_response(
                {"message": "سفارش با این آیدی یافت نشد.", "status": status.HTTP_404_NOT_FOUND},
                status.HTTP_404_NOT_FOUND
            )
        except PermissionDenied as e:
            return self.standard_response(
                {"message": str(e), "status": status.HTTP_403_FORBIDDEN},
                status.HTTP_403_FORBIDDEN
            )

class OrderStatusUpdateView(StandardAPIView):
    permission_classes = [IsOrderOwnerOrCollectorOrAdmin]

    @extend_schema(
        summary="به‌روزرسانی وضعیت سفارش",
        request=OrderStatusSerializer,
        responses={
            200: {"description": "وضعیت سفارش با موفقیت به‌روزرسانی شد."},
            400: {"description": "خطا در درخواست، پیام خطا در پاسخ."},
            403: {"description": "عدم دسترسی به این عملیات."},
            404: {"description": "سفارش یافت نشد."}
        }
    )
    def patch(self, request, order_id):
        try:
            order = OrderService().get_order_detail(order_id)
            self.check_object_permissions(request, order)
            serializer = OrderStatusSerializer(data=request.data, context={'order': order})
            if serializer.is_valid():
                service = OrderService()
                updated_order = service.update_order_status(
                    order_id,
                    request.user,
                    serializer.validated_data['status']
                )
                serializer = OrderSerializer(updated_order, context={'request': request})
                return self.standard_response(
                    serializer.data,
                    status.HTTP_200_OK
                )
            # استخراج پیام خطا از serializer.errors
            error_message = next(iter(serializer.errors.values()))[0] if serializer.errors else "خطا در اعتبارسنجی"
            return self.standard_response(
                {"data": error_message},
                status.HTTP_400_BAD_REQUEST
            )
        except ObjectDoesNotExist:
            return self.standard_response(
                {"message": "سفارش با این آیدی یافت نشد.", "status": status.HTTP_404_NOT_FOUND},
                status.HTTP_404_NOT_FOUND
            )
        except PermissionDenied as e:
            return self.standard_response(
                {"message": str(e), "status": status.HTTP_403_FORBIDDEN},
                status.HTTP_403_FORBIDDEN
            )

class OrderManagementUpdateView(StandardAPIView):
    """Update operational fields from the desktop operations panel."""

    permission_classes = [IsOperatorOrAdmin]

    @extend_schema(
        summary="مدیریت سفارش توسط اپراتور",
        request=OrderManagementSerializer,
        responses={
            200: {"description": "سفارش با موفقیت به‌روزرسانی شد."},
            400: {"description": "خطا در داده‌های ارسالی."},
            403: {"description": "عدم دسترسی به این عملیات."},
            404: {"description": "سفارش یافت نشد."},
        },
    )
    def patch(self, request, order_id):
        try:
            order = OrderService().get_order_detail(order_id)
            serializer = OrderManagementSerializer(
                data=request.data,
                context={'order': order},
            )
            if not serializer.is_valid():
                return self.standard_response(serializer.errors, status.HTTP_400_BAD_REQUEST)

            carrier = serializer.validated_data.get('carrier')
            new_status = serializer.validated_data.get('status')

            if carrier is not None or 'carrier' in serializer.validated_data:
                order.carrier = carrier
                order.save(update_fields=['carrier'])

            if new_status:
                order = OrderService().update_order_status(
                    order_id,
                    request.user,
                    new_status,
                )

            order = OrderService().get_order_detail(order_id)
            return self.standard_response(
                OrderSerializer(order, context={'request': request}).data,
                status.HTTP_200_OK,
            )
        except ObjectDoesNotExist:
            return self.standard_response(
                {"message": "سفارش با این آیدی یافت نشد."},
                status.HTTP_404_NOT_FOUND,
            )
        except (PermissionDenied, ValidationError, DRFValidationError) as exc:
            return self.standard_response(
                {"message": str(exc)},
                status.HTTP_400_BAD_REQUEST,
            )

class OrderImageUploadView(StandardAPIView):
    permission_classes = [IsAdminOrCarrierCollector]

    @extend_schema(
        summary="آپلود تصویر برای سفارش",
        request=OrderImageSerializer,
        responses={
            201: {"description": "تصویر با موفقیت آپلود شد."},
            400: {"description": "خطا در درخواست، پیام خطا در پاسخ."},
            403: {"description": "عدم دسترسی به این عملیات."},
            404: {"description": "سفارش یافت نشد."}
        }
    )
    def post(self, request, order_id):
        try:
            order = OrderService().get_order_detail(order_id)
            self.check_object_permissions(request, order)
            if 'image' not in request.FILES:
                return self.standard_response(
                    {"message": "فایل تصویر با کلید 'image' الزامی است.", "status": status.HTTP_400_BAD_REQUEST},
                    status.HTTP_400_BAD_REQUEST
                )
            data = {'image': request.FILES['image']}
            serializer = OrderImageSerializer(data=data)
            if serializer.is_valid():
                service = OrderService()
                order = service.add_images_to_order(order_id, request.user, [serializer.validated_data['image']])
                serializer = OrderSerializer(order, context={'request': request})
                return self.standard_response(
                    serializer.data,
                    status.HTTP_201_CREATED
                )
            return self.standard_response(
                {"message": serializer.errors, "status": status.HTTP_400_BAD_REQUEST},
                status.HTTP_400_BAD_REQUEST
            )
        except ObjectDoesNotExist:
            return self.standard_response(
                {"message": "سفارش با این آیدی یافت نشد.", "status": status.HTTP_404_NOT_FOUND},
                status.HTTP_404_NOT_FOUND
            )
        except PermissionDenied as e:
            return self.standard_response(
                {"message": str(e), "status": status.HTTP_403_FORBIDDEN},
                status.HTTP_403_FORBIDDEN
            )

class VehicleTypeListView(StandardAPIView):
    permission_classes = [IsAuthenticatedUser]

    @extend_schema(
        summary="دریافت لیست انواع ناوگان",
        responses={
            200: {"description": "لیست انواع ناوگان با موفقیت دریافت شد."},
            403: {"description": "عدم دسترسی به این عملیات."}
        }
    )
    def get(self, request):
        try:
            vehicle_types = VehicleType.objects.all()
            serializer = VehicleTypeSerializer(vehicle_types, many=True, context={'request': request})
            return self.standard_response(
                serializer.data,
                status.HTTP_200_OK
            )
        except Exception as e:
            logger.error(f"Error retrieving vehicle types: {str(e)}")
            return self.standard_response(
                {"message": str(e), "status": status.HTTP_400_BAD_REQUEST},
                status.HTTP_400_BAD_REQUEST
            )

class SystemSettingsView(StandardAPIView):
    permission_classes = [IsAuthenticatedUser]

    @extend_schema(
        summary="دریافت تنظیمات سیستم",
        description="دریافت تنظیمات سیستمی شامل تصاویر اسلایدر و وضعیت سفارش.",
        responses={
            200: SystemSettingsSerializer,
            403: {"description": "عدم دسترسی به این عملیات."},
            404: {"description": "تنظیمات سیستمی یافت نشد."},
            400: {"description": "خطا در دریافت تنظیمات."}
        }
    )
    def get(self, request):
        try:
            settings = SystemSettings.objects.first()
            if not settings:
                return self.standard_response(
                    data={"message": "تنظیمات سیستمی یافت نشد.", "status": status.HTTP_404_NOT_FOUND},
                    status_code=status.HTTP_404_NOT_FOUND
                )
            serializer = SystemSettingsSerializer(settings, context={'request': request})
            return self.standard_response(
                data=serializer.data,
                status_code=status.HTTP_200_OK
            )
        except Exception as e:
            logger.error(f"Error retrieving system settings: {str(e)}")
            return self.standard_response(
                data={"message": str(e), "status": status.HTTP_400_BAD_REQUEST},
                status_code=status.HTTP_400_BAD_REQUEST
            )


# View for updating can_create_order
class SystemSettingsUpdateView(StandardAPIView):
    permission_classes = [IsOperatorOrAdmin]

    @extend_schema(
        summary="به‌روزرسانی تنظیمات امکان ثبت سفارش",
        description="تغییر مقدار can_create_order به True یا False برای تنظیمات سیستمی.",
        request=SystemSettingsUpdateSerializer,
        responses={
            200: SystemSettingsUpdateSerializer,
            403: {"description": "عدم دسترسی به این عملیات."},
            404: {"description": "تنظیمات سیستمی یافت نشد."},
            400: {"description": "خطا در به‌روزرسانی تنظیمات."}
        }
    )
    def post(self, request):
        try:
            settings = SystemSettings.objects.first()
            if not settings:
                return self.standard_response(
                    data={"message": "تنظیمات سیستمی یافت نشد.", "status": status.HTTP_404_NOT_FOUND},
                    status_code=status.HTTP_404_NOT_FOUND
                )

            serializer = SystemSettingsUpdateSerializer(settings, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return self.standard_response(
                    data=serializer.data,
                    status_code=status.HTTP_200_OK
                )
            return self.standard_response(
                data={"message": serializer.errors, "status": status.HTTP_400_BAD_REQUEST},
                status_code=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            logger.error(f"Error updating system settings: {str(e)}")
            return self.standard_response(
                data={"message": str(e), "status": status.HTTP_400_BAD_REQUEST},
                status_code=status.HTTP_400_BAD_REQUEST
            )
