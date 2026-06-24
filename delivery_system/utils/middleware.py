import logging
import traceback
from django.http import JsonResponse
from rest_framework import status
from django.utils.deprecation import MiddlewareMixin
from django.conf import settings  # برای بررسی DEBUG

logger = logging.getLogger('django')

class StandardResponseMiddleware(MiddlewareMixin):
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        return response

    def process_exception(self, request, exception):
        # Log the error with detailed information
        stack_trace = traceback.format_exc()
        user = request.user if request.user.is_authenticated else 'Anonymous'
        logger.error(
            f"Internal Server Error: {str(exception)}",
            extra={
                'request_path': request.path,
                'user': user,
                'stack_trace': stack_trace
            }
        )

        # Determine error message based on DEBUG setting
        error_message = str(exception) if settings.DEBUG else "خطای داخلی سرور"

        # Return standardized JSON response
        return JsonResponse(
            {
                "message": error_message,
                "status": status.HTTP_500_INTERNAL_SERVER_ERROR
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )