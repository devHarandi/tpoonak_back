import io
import tempfile
from django.test import TestCase
from django.test import override_settings
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
from rest_framework.test import APIClient
from unittest.mock import patch

from apps.accounts.models import CustomUser, Profile
from utils.kavenegar_service import SmsDeliveryError


class AuthSmsTests(TestCase):
    @patch('apps.accounts.views.KavenegarService')
    def test_send_code_reports_sms_failure_without_exposing_code(self, sms_service):
        sms_service.return_value.send_sms.side_effect = SmsDeliveryError('provider unavailable')

        response = APIClient().post(
            '/api/accounts/auth/send-code',
            {'mobile': '09125550101'},
            format='json',
        )

        self.assertEqual(response.status_code, 503)
        self.assertNotIn('code', response.json().get('data', {}))
        self.assertTrue(CustomUser.objects.filter(mobile='09125550101').exists())


class ProfileImageUploadTests(TestCase):
    def test_profile_image_upload_is_optional_and_supported(self):
        user = CustomUser.objects.create(mobile='09125550102')
        Profile.objects.create(user=user, mobile=user.mobile)
        client = APIClient()
        client.force_authenticate(user=user)

        image_buffer = io.BytesIO()
        Image.new('RGB', (1, 1), color='white').save(image_buffer, format='PNG')
        image = SimpleUploadedFile(
            'avatar.png', image_buffer.getvalue(), content_type='image/png'
        )

        with tempfile.TemporaryDirectory() as media_root, override_settings(MEDIA_ROOT=media_root):
            response = client.patch(
                '/api/accounts/profile/update',
                {'profile_image': image},
                format='multipart',
            )

        self.assertEqual(response.status_code, 200)
        user.profile.refresh_from_db()
        self.assertTrue(user.profile.profile_image.name.startswith('profile_images/'))
        image_url = response.json()['data']['profile']['profile_image']
        self.assertIsNotNone(image_url, response.json())
        self.assertTrue(image_url.endswith('.png'))
