import io
import tempfile
from django.test import TestCase, override_settings
from django.test import override_settings
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
from rest_framework.test import APIClient
from unittest.mock import patch

from apps.accounts.models import CustomUser, Profile, Role, Transaction, WalletBalance
from kavenegar import APIException
from utils.kavenegar_service import KavenegarService, SmsDeliveryError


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

    @override_settings(KAVENEGAR_API_KEY='test-key')
    @patch('utils.kavenegar_service.KavenegarAPI')
    def test_kavenegar_insufficient_credit_is_reported_safely(self, kavenegar_api):
        kavenegar_api.return_value.verify_lookup.side_effect = APIException(
            'APIException[418] اعتبار شما کافی نمی باشد'.encode('utf-8')
        )

        with self.assertRaises(SmsDeliveryError) as raised:
            KavenegarService().send_sms(
                receptor='۰۹۱۲۵۹۴۹۵۱۴',
                template='send-otp-tipax',
                token='1234',
            )

        self.assertEqual(raised.exception.provider_status, 418)
        self.assertIn('اعتبار پنل پیامک کافی نیست', str(raised.exception))
        kavenegar_api.return_value.verify_lookup.assert_called_once_with({
            'receptor': '09125949514',
            'template': 'send-otp-tipax',
            'token': '1234',
            'type': 'sms',
        })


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


class ProfileUpdateTests(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create(mobile='09125550103')
        self.profile = Profile.objects.create(
            user=self.user,
            mobile=self.user.mobile,
            first_name='علی',
            last_name='رضایی',
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_user_can_switch_between_individual_and_company(self):
        company_response = self.client.patch(
            '/api/accounts/profile/update',
            {
                'first_name': 'علی',
                'last_name': 'رضایی',
                'customer_type': 'company',
                'company_name': 'شرکت نمونه',
            },
            format='json',
        )
        self.assertEqual(company_response.status_code, 200, company_response.content)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.customer_type, Profile.CUSTOMER_TYPE_COMPANY)
        self.assertEqual(self.profile.company_name, 'شرکت نمونه')

        individual_response = self.client.patch(
            '/api/accounts/profile/update',
            {'customer_type': 'individual'},
            format='json',
        )
        self.assertEqual(individual_response.status_code, 200, individual_response.content)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.customer_type, Profile.CUSTOMER_TYPE_INDIVIDUAL)
        self.assertEqual(self.profile.company_name, '')

    def test_mobile_is_read_only_in_profile_update(self):
        response = self.client.patch(
            '/api/accounts/profile/update',
            {'mobile': '09125550104'},
            format='json',
        )
        self.assertEqual(response.status_code, 200, response.content)
        self.user.refresh_from_db()
        self.assertEqual(self.user.mobile, '09125550103')


class AdminUserListTests(TestCase):
    def setUp(self):
        self.admin = CustomUser.objects.create(mobile='09125550200')
        admin_profile = Profile.objects.create(user=self.admin, mobile=self.admin.mobile)
        admin_profile.roles.add(Role.objects.create(name='Admin'))

        for index in range(3):
            user = CustomUser.objects.create(mobile=f'0912555020{index + 1}')
            Profile.objects.create(
                user=user,
                mobile=user.mobile,
                first_name='مشتری',
                last_name=f'تست {index + 1}',
            )

        self.client = APIClient()
        self.client.force_authenticate(user=self.admin)

    def test_user_list_search_is_paginated(self):
        response = self.client.get(
            '/api/accounts/users/list',
            {'search': 'تست', 'page': 1, 'page_size': 2},
        )

        self.assertEqual(response.status_code, 200, response.content)
        payload = response.json()
        self.assertEqual(len(payload['data']), 2)
        self.assertEqual(payload['pagination']['total_count'], 3)
        self.assertEqual(payload['pagination']['total_pages'], 2)

    def test_user_list_search_treats_persian_and_english_mobile_digits_as_equal(self):
        for search in ('09125550201', '۰۹۱۲۵۵۵۰۲۰۱', '٠٩١٢٥٥٥٠٢٠١'):
            response = self.client.get(
                '/api/accounts/users/list',
                {'search': search, 'page': 1, 'page_size': 10},
            )

            self.assertEqual(response.status_code, 200, response.content)
            payload = response.json()
            self.assertEqual(payload['pagination']['total_count'], 1)
            self.assertEqual(payload['data'][0]['mobile'], '09125550201')

    def test_transaction_list_search_is_paginated(self):
        customer = CustomUser.objects.create(mobile='09125550300')
        Profile.objects.create(
            user=customer,
            mobile=customer.mobile,
            first_name='مشتری',
            last_name='تراکنش',
        )
        customer_role = Role.objects.get_or_create(name='Customer')[0]
        wallet = WalletBalance.objects.create(user=customer, role=customer_role)
        for index in range(3):
            Transaction.objects.create(
                wallet_balance=wallet,
                amount=-100 * (index + 1),
                transaction_type='payment',
                description=f'پرداخت سفارش {index + 1}',
            )

        response = self.client.get(
            '/api/accounts/transactions',
            {'search': 'سفارش', 'page': 1, 'page_size': 2},
        )

        self.assertEqual(response.status_code, 200, response.content)
        payload = response.json()
        self.assertEqual(len(payload['data']['transactions']), 2)
        self.assertEqual(payload['pagination']['total_count'], 3)
        self.assertEqual(payload['data']['total_debt'], '-600.00')
