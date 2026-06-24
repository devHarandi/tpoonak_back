import logging
from django.conf import settings
from kavenegar import KavenegarAPI, APIException, HTTPException

# تنظیم لاگر برای ثبت خطاها
logger = logging.getLogger(__name__)


class KavenegarService:
    """Service for sending SMS via Kavenegar API."""

    def __init__(self):
        """Initialize Kavenegar API with API key from settings."""
        self.api = KavenegarAPI(settings.KAVENEGAR_API_KEY)

    def send_sms(self, receptor: str, template: str, token: str, sms_type: str = 'sms'):
        """
        Send SMS using Kavenegar verify_lookup API.

        Args:
            receptor (str): Phone number of the recipient
            template (str): Template name for the SMS
            token (str): Token to be used in the template
            sms_type (str): Type of message ('sms' or 'call')

        Returns:
            dict: Response from Kavenegar API if successful, None if failed
        """
        params = {
            'receptor': receptor,
            'template': template,
            'token': token,
            'type': sms_type,
        }

        try:
            response = self.api.verify_lookup(params)
            # logger.info(f"Kavenegar SMS sent successfully to {receptor}: {response}")
            return response
        except APIException as e:
            logger.error(f"Kavenegar API error: {str(e)}")
            return None
        except HTTPException as e:
            logger.error(f"Kavenegar HTTP error: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error in KavenegarService: {str(e)}")
            return None