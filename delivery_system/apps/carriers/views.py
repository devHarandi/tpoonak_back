from rest_framework import status
from drf_spectacular.utils import extend_schema
from rest_framework.permissions import IsAuthenticated
from rest_framework import viewsets
from .carrier_serializers import CarrierTypeSerializer
from apps.carriers.models import CarrierType
from ..accounts.permissions import IsSystemAdmin
from utils.views import StandardAPIView

class CarrierTypeViewSet(StandardAPIView,viewsets.ModelViewSet):
    """CRUD operations for CarrierType, accessible only to admins."""
    queryset = CarrierType.objects.all()
    serializer_class = CarrierTypeSerializer
    permission_classes = [IsSystemAdmin]

    @extend_schema(
        summary="لیست تمام انواع حامل",
        responses={
            200: {"description": "لیست انواع حامل با موفقیت دریافت شد."},
            400: {"description": "خطا در درخواست، پیام خطا در پاسخ."}
        }
    )
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return self.standard_response(
            serializer.data,
            status.HTTP_200_OK
        )

    @extend_schema(
        summary="ایجاد نوع حامل جدید",
        request=CarrierTypeSerializer,
        responses={
            201: {"description": "نوع حامل با موفقیت ایجاد شد."},
            400: {"description": "خطا در درخواست، پیام خطا در پاسخ."}
        }
    )
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            self.perform_create(serializer)
            return self.standard_response(
                serializer.data,
                status.HTTP_201_CREATED
            )
        return self.standard_response(
            serializer.errors,
            status.HTTP_400_BAD_REQUEST
        )

    @extend_schema(
        summary="دریافت جزئیات نوع حامل",
        responses={
            200: {"description": "جزئیات نوع حامل با موفقیت دریافت شد."},
            404: {"description": "نوع حامل یافت نشد."}
        }
    )
    def retrieve(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            serializer = self.get_serializer(instance)
            return self.standard_response(
                serializer.data,
                status.HTTP_200_OK
            )
        except CarrierType.DoesNotExist:
            return self.standard_response(
                {"error": "نوع حامل با این آیدی یافت نشد."},
                status.HTTP_404_NOT_FOUND
            )

    @extend_schema(
        summary="به‌روزرسانی نوع حامل",
        request=CarrierTypeSerializer,
        responses={
            200: {"description": "نوع حامل با موفقیت به‌روزرسانی شد."},
            400: {"description": "خطا در درخواست، پیام خطا در پاسخ."},
            404: {"description": "نوع حامل یافت نشد."}
        }
    )
    def update(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            serializer = self.get_serializer(instance, data=request.data, partial=False)
            if serializer.is_valid():
                self.perform_update(serializer)
                return self.standard_response(
                    serializer.data,
                    status.HTTP_200_OK
                )
            return self.standard_response(
                serializer.errors,
                status.HTTP_400_BAD_REQUEST
            )
        except CarrierType.DoesNotExist:
            return self.standard_response(
                {"error": "نوع حامل با این آیدی یافت نشد."},
                status.HTTP_404_NOT_FOUND
            )

    @extend_schema(
        summary="به‌روزرسانی جزئی نوع حامل",
        request=CarrierTypeSerializer,
        responses={
            200: {"description": "نوع حامل با موفقیت به‌روزرسانی شد."},
            400: {"description": "خطا در درخواست، پیام خطا در پاسخ."},
            404: {"description": "نوع حامل یافت نشد."}
        }
    )
    def partial_update(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            serializer = self.get_serializer(instance, data=request.data, partial=True)
            if serializer.is_valid():
                self.perform_update(serializer)
                return self.standard_response(
                    serializer.data,
                    status.HTTP_200_OK
                )
            return self.standard_response(
                serializer.errors,
                status.HTTP_400_BAD_REQUEST
            )
        except CarrierType.DoesNotExist:
            return self.standard_response(
                {"error": "نوع حامل با این آیدی یافت نشد."},
                status.HTTP_404_NOT_FOUND
            )

    @extend_schema(
        summary="حذف نوع حامل",
        responses={
            204: {"description": "نوع حامل با موفقیت حذف شد."},
            404: {"description": "نوع حامل یافت نشد."}
        }
    )
    def destroy(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            self.perform_destroy(instance)
            return self.standard_response(
                {},
                status.HTTP_204_NO_CONTENT
            )
        except CarrierType.DoesNotExist:
            return self.standard_response(
                {"error": "نوع حامل با این آیدی یافت نشد."},
                status.HTTP_404_NOT_FOUND
            )

class CarrierTypeListView(StandardAPIView):
    """List all active CarrierTypes, accessible to all authenticated users."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="لیست انواع حامل فعال",
        responses={
            200: {"description": "لیست انواع حامل فعال با موفقیت دریافت شد."}
        }
    )
    def get(self, request):
        carrier_types = CarrierType.objects.filter(is_active=True)
        serializer = CarrierTypeSerializer(carrier_types, many=True)
        return self.standard_response(
            serializer.data,
            status.HTTP_200_OK
        )