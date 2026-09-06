import logging
import re

from django.conf import settings
from kavenegar import KavenegarAPI, APIException, HTTPException

from utils.text import normalize_digits

# تنظیم لاگر برای ثبت خطاها
logger = logging.getLogger(__name__)


class SmsDeliveryError(Exception):
    """خطای قابل‌مدیریت در ارتباط یا پذیرش پیامک توسط کاوه‌نگار."""

    def __init__(self, message, provider_status=None):
        super().__init__(message)
        self.provider_status = provider_status


def _provider_status_and_message(exception):
    """Extract Kavenegar's numeric status without exposing provider details to users."""
    raw_message = exception.args[0] if exception.args else ''
    if isinstance(raw_message, bytes):
        raw_message = raw_message.decode('utf-8', errors='replace')
    raw_message = str(raw_message)
    match = re.search(r'APIException\[(\d+)\]\s*(.*)', raw_message)
    if not match:
        return None, raw_message
    return int(match.group(1)), match.group(2).strip()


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
        receptor = normalize_digits(str(receptor or '').strip())
        template = str(template or '').strip()

        if not receptor or not template:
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
            provider_status, provider_message = _provider_status_and_message(e)
            logger.error(
                'Kavenegar API error: status=%s template=%s receptor=%s error=%s',
                provider_status, template, _mask_receptor(receptor), provider_message
            )
            if provider_status == 418:
                raise SmsDeliveryError(
                    'اعتبار پنل پیامک کافی نیست. لطفاً حساب کاوه‌نگار را شارژ کنید و دوباره تلاش کنید.',
                    provider_status=provider_status,
                ) from e
            raise SmsDeliveryError(
                'ارسال پیامک توسط سرویس‌دهنده رد شد.',
                provider_status=provider_status,
            ) from e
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
