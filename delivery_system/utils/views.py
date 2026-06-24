from rest_framework.views import APIView
from utils.response_utils import format_success_response, format_error_response
from rest_framework import status

class StandardAPIView(APIView):
    """Base APIView to standardize success and error responses."""
    def standard_response(self, data, status_code):
        if status_code in [status.HTTP_200_OK, status.HTTP_201_CREATED]:
            return format_success_response(data, status_code)
        return format_error_response(data, status_code)