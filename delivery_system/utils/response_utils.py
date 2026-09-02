from rest_framework.exceptions import PermissionDenied
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def custom_exception_handler_new(exc, context):
    # ابتدا هندلر پیش‌فرض DRF رو فراخوانی می‌کنیم
    response = exception_handler(exc, context)

    # اگر خطا PermissionDenied بود، فرمت پاسخ رو تغییر می‌دیم
    if isinstance(exc, PermissionDenied):
        return Response(
            {
                "message": str(exc),
                "status": response.status_code
            },
            status=response.status_code
        )

    # برای سایر خطاها، پاسخ پیش‌فرض رو برمی‌گردونیم
    return response


def custom_exception_handler(exc, context):
    """Custom exception handler to standardize error responses."""
    response = exception_handler(exc, context)

    if response is not None:
        message = response.data
        if isinstance(message, dict):
            message = "; ".join([f"{field}: {', '.join(errors) if isinstance(errors, list) else errors}" for field, errors in message.items()])
        elif isinstance(message, list):
            message = "; ".join(message)
        elif not isinstance(message, str):
            message = str(message)

        response.data = {
            "message": message or "خطا در پردازش درخواست",
            "status": response.status_code
        }
    else:
        response = Response(
            {
                "message": str(exc) or "خطای داخلی سرور",
                "status": status.HTTP_500_INTERNAL_SERVER_ERROR
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

    return response

def format_success_response(data, status_code):
    """قالب‌بندی پاسخ برای درخواست‌های موفق"""
    return Response({
        "message": "درخواست با موفقیت انجام شد",
        "status": status_code,
        "data": data
    }, status=status_code)

def format_error_response(data, status_code):
    """قالب‌بندی پاسخ برای درخواست‌های ناموفق"""
    if isinstance(data, dict):
        message = data.get("message", "خطایی رخ داده است")
        details = data.get("data")
        if details is None:
            # serializer.errors معمولاً مستقیماً به این تابع داده می‌شود.
            # آن را داخل data نگه می‌داریم تا کلاینت بتواند خطای هر فیلد را نمایش دهد.
            details = data if "message" not in data else {}
    else:
        message = str(data) if data else "خطایی رخ داده است"
        details = {}

    return Response({
        "message": message,
        "status": status_code,
        "data": details,
    }, status=status_code)
