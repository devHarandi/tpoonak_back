import logging
from django.conf import settings
from kavenegar import KavenegarAPI, APIException, HTTPException

# تنظیم لاگر برای ثبت خطاها
logger = logging.getLogger(__name__)


class SmsDeliveryError(Exception):
    """خطای قابل‌مدیریت در ارتباط یا پذیرش پیامک توسط کاوه‌نگار."""


def _mask_receptor(receptor: str) -> str:
    receptor = str(receptor or '')
    if len(receptor) < 5:
        return '***'
    return f'{receptor[:3]}***{receptor[-2:]}'


class KavenegarService:
    """Service for sending SMS via Kavenegar API."""

    def __init__(self):
        """Initialize Kavenegar API with API key from settings."""
        api_key = (getattr(settings, 'KAVENEGAR_API_KEY', '') or '').strip()
        if not api_key:
            raise SmsDeliveryError('کلید سرویس پیامک تنظیم نشده است.')
        self.api = KavenegarAPI(api_key)

    def send_sms(self, receptor: str, template: str, token: str, sms_type: str = 'sms'):
        """
        Send SMS using Kavenegar verify_lookup API.

        Args:
            receptor (str): Phone number of the recipient
            template (str): Template name for the SMS
            token (str): Token to be used in the template
            sms_type (str): Type of message ('sms' or 'call')

        Raises:
            SmsDeliveryError: If the request is rejected or the provider is unavailable.
        """
        if not str(receptor or '').strip() or not str(template or '').strip():
            raise SmsDeliveryError('گیرنده یا قالب پیامک مشخص نشده است.')

        params = {
            'receptor': receptor,
            'template': template,
            'token': token,
            'type': sms_type,
        }

        try:
            response = self.api.verify_lookup(params)
            if not response:
                raise SmsDeliveryError('کاوه‌نگار درخواست پیامک را نپذیرفت.')
            logger.info(
                'Kavenegar SMS accepted: template=%s receptor=%s',
                template,
                _mask_receptor(receptor),
            )
            return response
        except APIException as e:
            logger.error(
                'Kavenegar API error: template=%s receptor=%s error=%s',
                template, _mask_receptor(receptor), str(e)
            )
            raise SmsDeliveryError('ارسال پیامک توسط سرویس‌دهنده رد شد.') from e
        except HTTPException as e:
            logger.error(
                'Kavenegar HTTP error: template=%s receptor=%s error=%s',
                template, _mask_receptor(receptor), str(e)
            )
            raise SmsDeliveryError('ارتباط با سرویس پیامک برقرار نشد.') from e
        except SmsDeliveryError:
            raise
        except Exception as e:
            logger.error(
                'Unexpected Kavenegar error: template=%s receptor=%s error=%s',
                template, _mask_receptor(receptor), str(e)
            )
            raise SmsDeliveryError('ارسال پیامک انجام نشد.') from e
