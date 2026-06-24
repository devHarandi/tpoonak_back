from rest_framework import status
from drf_spectacular.utils import extend_schema
from apps.accounts.permissions import IsSystemAdmin
from .serializers import PackageSerializer
from .services.package_service import PackageService
from utils.views import StandardAPIView

class PackageCreateView(StandardAPIView):
    permission_classes = [IsSystemAdmin]

    @extend_schema(
        summary="ایجاد بسته جدید",
        request=PackageSerializer,
        responses={
            201: {"description": "بسته با موفقیت ایجاد شد."},
            400: {"description": "خطا در درخواست، پیام خطا در پاسخ."}
        }
    )
    def post(self, request):
        serializer = PackageSerializer(data=request.data)
        if serializer.is_valid():
            package_service = PackageService()
            try:
                package = package_service.create_package(
                    name=serializer.validated_data['name'],
                    price=serializer.validated_data['price'],
                    packaging_price=serializer.validated_data.get('packaging_price'),
                    width=serializer.validated_data.get('width'),
                    height=serializer.validated_data.get('height'),
                    length=serializer.validated_data.get('length'),
                    is_active=serializer.validated_data.get('is_active', True)
                )
                serializer = PackageSerializer(package)
                return self.standard_response(
                    serializer.data,
                    status.HTTP_201_CREATED
                )
            except Exception as e:
                return self.standard_response(
                    {"error": str(e)},
                    status.HTTP_400_BAD_REQUEST
                )
        return self.standard_response(
            serializer.errors,
            status.HTTP_400_BAD_REQUEST
        )

class PackageDetailView(StandardAPIView):

    @extend_schema(
        summary="دریافت اطلاعات بسته با شناسه",
        responses={
            200: {"description": "بسته با موفقیت دریافت شد."},
            400: {"description": "خطا در درخواست، پیام خطا در پاسخ."}
        }
    )
    def get(self, request, package_id):
        package_service = PackageService()
        try:
            package = package_service.get_package(package_id)
            serializer = PackageSerializer(package)
            return self.standard_response(
                serializer.data,
                status.HTTP_200_OK
            )
        except Exception as e:
            return self.standard_response(
                {"error": str(e)},
                status.HTTP_400_BAD_REQUEST
            )

class PackageListView(StandardAPIView):

    @extend_schema(
        summary="لیست تمام بسته‌ها",
        responses={
            200: {"description": "لیست بسته‌ها با موفقیت دریافت شد."},
            400: {"description": "خطا در درخواست، پیام خطا در پاسخ."}
        }
    )
    def get(self, request):
        package_service = PackageService()
        try:
            packages = package_service.list_packages(is_active=True)
            serializer = PackageSerializer(packages, many=True)
            return self.standard_response(
                serializer.data,
                status.HTTP_200_OK
            )
        except Exception as e:
            return self.standard_response(
                {"error": str(e)},
                status.HTTP_400_BAD_REQUEST
            )

class PackageUpdateView(StandardAPIView):
    permission_classes = [IsSystemAdmin]

    @extend_schema(
        summary="به‌روزرسانی بسته",
        request=PackageSerializer,
        responses={
            200: {"description": "بسته با موفقیت به‌روزرسانی شد."},
            400: {"description": "خطا در درخواست، پیام خطا در پاسخ."}
        }
    )
    def patch(self, request, package_id):
        serializer = PackageSerializer(data=request.data, partial=True)
        if serializer.is_valid():
            package_service = PackageService()
            try:
                package = package_service.update_package(package_id, serializer.validated_data)
                serializer = PackageSerializer(package)
                return self.standard_response(
                    serializer.data,
                    status.HTTP_200_OK
                )
            except Exception as e:
                return self.standard_response(
                    {"error": str(e)},
                    status.HTTP_400_BAD_REQUEST
                )
        return self.standard_response(
            serializer.errors,
            status.HTTP_400_BAD_REQUEST
        )

class PackageDeleteView(StandardAPIView):
    permission_classes = [IsSystemAdmin]

    @extend_schema(
        summary="حذف بسته",
        responses={
            204: {"description": "بسته با موفقیت حذف شد."},
            400: {"description": "خطا در درخواست، پیام خطا در پاسخ."}
        }
    )
    def delete(self, request, package_id):
        package_service = PackageService()
        try:
            package_service.delete_package(package_id)
            return self.standard_response(
                {},
                status.HTTP_204_NO_CONTENT
            )
        except Exception as e:
            return self.standard_response(
                {"error": str(e)},
                status.HTTP_400_BAD_REQUEST
            )