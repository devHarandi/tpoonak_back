"""تست‌های رفتاری برای تغییرات درخواستی: حریم موبایل جمع‌آورنده، لغو توسط مشتری و سیاست پیامک."""
from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from apps.accounts.models import CustomUser, Profile, Role, Address
from apps.carriers.models import CarrierType
from apps.orders.models import Order, OrderPackage, VehicleType
from apps.orders.services.order_service import OrderService
from apps.packages.models import Package


def make_user(mobile, roles, company_name=''):
    user = CustomUser.objects.create(mobile=mobile)
    profile, _ = Profile.objects.get_or_create(user=user, defaults={'mobile': mobile})
    profile.company_name = company_name
    profile.customer_type = Profile.CUSTOMER_TYPE_COMPANY if company_name else Profile.CUSTOMER_TYPE_INDIVIDUAL
    profile.first_name = 'نام'
    profile.last_name = mobile[-4:]
    profile.save()
    for name in roles:
        role, _ = Role.objects.get_or_create(name=name)
        profile.roles.add(role)
    return user


class OrderFlowTests(TestCase):
    def setUp(self):
        self.customer = make_user('09120000001', ['Customer'], company_name='شرکت آلفا')
        self.collector = make_user('09120000002', ['Collector'])
        self.admin = make_user('09120000003', ['Admin'])
        self.operator = make_user('09120000005', ['Operator'])

        self.carrier_type = CarrierType.objects.create(title='تیپاکس')
        self.vehicle_type = VehicleType.objects.create(name='موتور')
        self.package = Package.objects.create(name='کارتن', price=1000, packaging_price=500)
        self.address = Address.objects.create(
            user=self.customer, name='دفتر', address='تهران', latitude=35.7, longitude=51.4
        )

    def make_order(self, status='pending', carrier=None):
        order = Order.objects.create(
            user=self.customer, carrier_type=self.carrier_type, vehicle_type=self.vehicle_type,
            address=self.address, status=status, carrier=carrier, total_amount=3000,
        )
        OrderPackage.objects.create(order=order, package=self.package, quantity=3, packaging_quantity=1)
        return order

    def client_for(self, user):
        client = APIClient()
        client.force_authenticate(user=user)
        return client

    # ---------- ۳: شماره‌ی جمع‌آورنده نباید به مشتری برسد ----------
    def test_customer_never_sees_carrier_mobile(self):
        order = self.make_order(status='collected', carrier=self.collector)
        response = self.client_for(self.customer).get(f'/api/orders/{order.id}')
        carrier = response.json()['data']['carrier']

        self.assertEqual(carrier['first_name'], 'نام')
        self.assertNotIn('mobile', carrier)
        self.assertNotIn('profile', carrier)
        # شماره در هیچ جای پاسخ نباشد
        self.assertNotIn(self.collector.mobile, response.content.decode())

    def test_customer_order_list_hides_carrier_mobile(self):
        self.make_order(status='collected', carrier=self.collector)
        response = self.client_for(self.customer).get('/api/orders/my-orders')
        self.assertNotIn(self.collector.mobile, response.content.decode())

    def test_customer_sees_optional_carrier_image_without_mobile(self):
        self.collector.profile.profile_image = 'profile_images/collector.jpg'
        self.collector.profile.save(update_fields=['profile_image'])
        order = self.make_order(status='collected', carrier=self.collector)
        response = self.client_for(self.customer).get(f'/api/orders/{order.id}')
        carrier = response.json()['data']['carrier']

        self.assertTrue(carrier['profile_image'].endswith('/media/profile_images/collector.jpg'))
        self.assertNotIn('mobile', carrier)
        self.assertNotIn(self.collector.mobile, response.content.decode())

    def test_admin_still_sees_carrier_mobile(self):
        order = self.make_order(status='collected', carrier=self.collector)
        response = self.client_for(self.admin).get(f'/api/orders/{order.id}')
        self.assertEqual(response.json()['data']['carrier']['mobile'], self.collector.mobile)

    def test_collector_still_sees_carrier_mobile(self):
        order = self.make_order(status='collected', carrier=self.collector)
        response = self.client_for(self.collector).get(f'/api/orders/{order.id}')
        self.assertEqual(response.json()['data']['carrier']['mobile'], self.collector.mobile)

    # ---------- ۱ و ۲: نام شرکت و تعداد در خروجی سفارش ----------
    def test_order_exposes_company_name_and_quantity(self):
        order = self.make_order()
        data = self.client_for(self.collector).get(f'/api/orders/{order.id}').json()['data']
        self.assertEqual(data['user_company_name'], 'شرکت آلفا')
        self.assertEqual(data['total_quantity'], 3)

    def test_profile_update_saves_company_name(self):
        response = self.client_for(self.customer).patch(
            '/api/accounts/profile/update',
            {'first_name': 'علی', 'last_name': 'رضایی', 'company_name': 'شرکت بتا'},
            format='json',
        )
        self.assertEqual(response.status_code, 200)
        self.customer.profile.refresh_from_db()
        self.assertEqual(self.customer.profile.company_name, 'شرکت بتا')

    def test_profile_get_returns_company_name(self):
        data = self.client_for(self.customer).get('/api/accounts/profile/get').json()['data']
        self.assertEqual(data['profile']['company_name'], 'شرکت آلفا')

    def test_company_profile_requires_company_name(self):
        response = self.client_for(self.customer).patch(
            '/api/accounts/profile/update',
            {'customer_type': 'company', 'company_name': ''},
            format='json',
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn('company_name', response.json()['data'])

    def test_individual_profile_clears_company_name(self):
        response = self.client_for(self.customer).patch(
            '/api/accounts/profile/update',
            {'customer_type': 'individual', 'company_name': 'شرکت قدیمی'},
            format='json',
        )
        self.assertEqual(response.status_code, 200)
        self.customer.profile.refresh_from_db()
        self.assertEqual(self.customer.profile.customer_type, Profile.CUSTOMER_TYPE_INDIVIDUAL)
        self.assertEqual(self.customer.profile.company_name, '')

    # ---------- ۶: لغو توسط مشتری ----------
    def test_customer_can_cancel_pending_order(self):
        order = self.make_order(status='pending')
        response = self.client_for(self.customer).patch(
            f'/api/orders/{order.id}/status', {'status': 'canceled'}, format='json'
        )
        self.assertEqual(response.status_code, 200)
        order.refresh_from_db()
        self.assertEqual(order.status, 'canceled')

    def test_customer_cannot_cancel_after_collection(self):
        order = self.make_order(status='collected', carrier=self.collector)
        response = self.client_for(self.customer).patch(
            f'/api/orders/{order.id}/status', {'status': 'canceled'}, format='json'
        )
        self.assertEqual(response.status_code, 403)
        order.refresh_from_db()
        self.assertEqual(order.status, 'collected')

    def test_customer_cannot_push_order_forward(self):
        """مشتری نباید بتواند سفارش خودش را «جمع‌آوری شده» اعلام کند."""
        order = self.make_order(status='pending')
        response = self.client_for(self.customer).patch(
            f'/api/orders/{order.id}/status', {'status': 'collected'}, format='json'
        )
        self.assertEqual(response.status_code, 403)
        order.refresh_from_db()
        self.assertEqual(order.status, 'pending')

    def test_customer_cannot_cancel_someone_elses_order(self):
        other = make_user('09120000004', ['Customer'])
        order = self.make_order(status='pending')
        response = self.client_for(other).patch(
            f'/api/orders/{order.id}/status', {'status': 'canceled'}, format='json'
        )
        self.assertEqual(response.status_code, 403)

    # ---------- ۵: سیاست پیامکِ مشتری ----------
    @patch('apps.orders.services.order_service.KavenegarService')
    def test_sms_sent_on_collected(self, sms):
        order = self.make_order(status='pending')
        OrderService().update_order_status(order.id, self.collector, 'collected')
        sms.return_value.send_sms.assert_called_once()
        self.assertEqual(
            sms.return_value.send_sms.call_args.kwargs['template'],
            'accept-order-by-collector-tipax',
        )

    @patch('apps.orders.services.order_service.KavenegarService')
    def test_sms_sent_on_transferred_to_branch(self, sms):
        order = self.make_order(status='collected', carrier=self.collector)
        OrderService().update_order_status(order.id, self.collector, 'transferred_to_tipax')
        self.assertEqual(
            sms.return_value.send_sms.call_args.kwargs['template'],
            'order-get-completed-tipax',
        )

    @patch('apps.orders.services.order_service.KavenegarService')
    def test_no_sms_on_delivered_or_cancel(self, sms):
        order = self.make_order(status='transferred_to_tipax', carrier=self.collector)
        OrderService().update_order_status(order.id, self.collector, 'delivered')
        sms.return_value.send_sms.assert_not_called()

        order2 = self.make_order(status='pending')
        OrderService().update_order_status(order2.id, self.customer, 'canceled')
        sms.return_value.send_sms.assert_not_called()

    @patch('apps.orders.views.KavenegarService')
    @patch('apps.orders.services.order_service.OrderService.send_sms_to_collectors_after_order')
    def test_no_customer_sms_on_order_create(self, _collector_sms, sms_in_view):
        payload = {
            'carrier_type_id': self.carrier_type.id,
            'vehicle_type_id': self.vehicle_type.id,
            'address_id': self.address.id,
            'packages': [{'package_id': self.package.id, 'quantity': 2, 'packaging_quantity': 0}],
        }
        with patch('apps.orders.views.timezone') as tz:
            tz.now.return_value.time.return_value.hour = 9
            tz.now.return_value.time.return_value.minute = 0
            tz.now.return_value.weekday.return_value = 0
            response = self.client_for(self.customer).post('/api/orders/create', payload, format='json')

        self.assertEqual(response.status_code, 201)
        sms_in_view.return_value.send_sms.assert_not_called()

    # ---------- ۷: زمان تأیید جمع‌آوری برای شمارش معکوس ----------
    def test_collected_at_is_set_and_returned(self):
        order = self.make_order(status='pending')
        OrderService().update_order_status(order.id, self.collector, 'collected')
        data = self.client_for(self.customer).get(f'/api/orders/{order.id}').json()['data']
        self.assertIsNotNone(data['collected_at'])

    # ---------- پنل عملیات ----------
    def test_operator_can_list_orders_and_manage_assignment(self):
        order = self.make_order(status='pending')

        list_response = self.client_for(self.operator).get('/api/orders/all-orders')
        self.assertEqual(list_response.status_code, 200)

        manage_response = self.client_for(self.operator).patch(
            f'/api/orders/{order.id}/manage',
            {'carrier_id': self.collector.id, 'status': 'collected'},
            format='json',
        )
        self.assertEqual(manage_response.status_code, 200, manage_response.content)
        order.refresh_from_db()
        self.assertEqual(order.status, 'collected')
        self.assertEqual(order.carrier_id, self.collector.id)

    def test_order_list_search_is_paginated_and_compact(self):
        self.make_order()
        self.make_order()
        self.make_order()

        response = self.client_for(self.operator).get(
            '/api/orders/all-orders',
            {'search': 'شرکت آلفا', 'page': 1, 'page_size': 2},
        )

        self.assertEqual(response.status_code, 200, response.content)
        payload = response.json()
        self.assertEqual(len(payload['data']), 2)
        self.assertEqual(payload['pagination']['total_count'], 3)
        self.assertNotIn('images', payload['data'][0])
        self.assertNotIn('packages', payload['data'][0])

    def test_order_list_search_treats_persian_and_english_mobile_digits_as_equal(self):
        self.make_order()

        for search in ('09120000001', '۰۹۱۲۰۰۰۰۰۰۱', '٠٩١٢٠٠٠٠٠٠١'):
            response = self.client_for(self.operator).get(
                '/api/orders/all-orders',
                {'search': search, 'page': 1, 'page_size': 10},
            )

            self.assertEqual(response.status_code, 200, response.content)
            payload = response.json()
            self.assertEqual(payload['pagination']['total_count'], 1)
            self.assertEqual(payload['data'][0]['user_mobile'], '09120000001')

    def test_operator_cannot_assign_admin_role_when_creating_user(self):
        admin_role = Role.objects.get_or_create(name='Admin')[0]
        response = self.client_for(self.operator).post(
            '/api/accounts/users/create',
            {
                'mobile': '09120000006',
                'first_name': 'اپراتور',
                'last_name': 'جدید',
                'role_ids': [admin_role.id],
            },
            format='json',
        )
        self.assertEqual(response.status_code, 403)

    def test_operator_can_create_customer(self):
        customer_role = Role.objects.get_or_create(name='Customer')[0]
        response = self.client_for(self.operator).post(
            '/api/accounts/users/create',
            {
                'mobile': '09120000007',
                'first_name': 'مشتری',
                'last_name': 'جدید',
                'role_ids': [customer_role.id],
            },
            format='json',
        )
        self.assertEqual(response.status_code, 201, response.content)
        self.assertTrue(CustomUser.objects.filter(mobile='09120000007').exists())
