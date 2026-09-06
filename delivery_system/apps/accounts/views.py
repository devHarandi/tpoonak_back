from rest_framework.views import APIView
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, BasePermission, AllowAny
from drf_spectacular.utils import extend_schema
from rest_framework.exceptions import NotFound, PermissionDenied
from django.conf import settings
from django.db.models import Q

from utils.middleware import logger
from .serializers import (
    SendCodeSerializer, VerifyCodeSerializer, UserSerializer,
    ProfileCompletionSerializer, ProfileSerializer, AddressSerializer,
    AddressWithUserSerializer, WalletBalanceSerializer, TransactionSerializer,
    SettlementSerializer, UserWithBalanceSerializer, CreateUserSerializer,
    RemoveRoleSerializer, AssignRoleSerializer,RoleSerializer
)
from .services.user_service import UserService
from .services.auth_service import AuthService
from .services.profile_service import ProfileService
from .services.address_service import AddressService
from .services.wallet_service import WalletService
from .permissions import (
    IsAddressOwner,
    IsOperatorOrAdmin,
    IsOwnerOrOperatorOrAdmin,
    IsSystemAdmin,
)
from apps.accounts.models import CustomUser, Role
from utils.views import StandardAPIView
from utils.pagination import paginate_queryset, paginated_success_response
from utils.kavenegar_service import KavenegarService, SmsDeliveryError
from utils.text import digit_search_variants, normalize_digits

class ResendCodeView(StandardAPIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = SendCodeSerializer(data=request.data)
        if serializer.is_valid():
            auth_service = AuthService()
            code = auth_service.resend_code(serializer.validated_data['mobile'])

            try:
                KavenegarService().send_sms(
                    receptor=serializer.validated_data['mobile'],
                    template=settings.KAVENEGAR_OTP_TEMPLATE,
                    token=f"{code}",
                    sms_type="sms"
                )
            except SmsDeliveryError as exc:
                logger.error('OTP resend failed for mobile=%s: %s', serializer.validated_data['mobile'], exc)
                return self.standard_response(
                    {'message': str(exc) or 'در حال حاضر امکان ارسال پیامک وجود ندارد. لطفاً کمی بعد تلاش کنید.'},
                    status.HTTP_503_SERVICE_UNAVAILABLE,
                )
            return self.standard_response(
                {
                    'message': 'کد تأیید با موفقیت ارسال شد.',
                    'mobile': serializer.validated_data['mobile']
                },
                status.HTTP_200_OK
            )
        return self.standard_response(serializer.errors, status.HTTP_400_BAD_REQUEST)

class SendCodeView(StandardAPIView):
    permission_classes = [AllowAny]

    @extend_schema(
        summary="ارسال کد تأیید به موبایل",
        request=SendCodeSerializer,
        responses={
            200: {"description": "کد تأیید با موفقیت ارسال شد."},
            400: {"description": "خطا در درخواست، پیام خطا در پاسخ."}
        }
    )
    def post(self, request):
        serializer = SendCodeSerializer(data=request.data)
        if serializer.is_valid():
            mobile = serializer.validated_data['mobile']
            user_service = UserService()
            auth_service = AuthService()
            user = user_service.get_or_create_user_by_mobile(mobile)
            code = auth_service.generate_verification_code(user)

            try:
                KavenegarService().send_sms(
                    receptor=mobile,
                    template=settings.KAVENEGAR_OTP_TEMPLATE,
                    token=f"{code}",
                    sms_type="sms"
                )
            except SmsDeliveryError as exc:
                logger.error('OTP send failed for mobile=%s: %s', mobile, exc)
                return self.standard_response(
                    {'message': str(exc) or 'در حال حاضر امکان ارسال پیامک وجود ندارد. لطفاً کمی بعد تلاش کنید.'},
                    status.HTTP_503_SERVICE_UNAVAILABLE,
                )
            return self.standard_response(
                {"message": "کد تأیید ارسال شد.", "mobile": mobile},
                status.HTTP_200_OK
            )
        return self.standard_response(serializer.errors, status.HTTP_400_BAD_REQUEST)

class VerifyCodeView(StandardAPIView):
    permission_classes = [AllowAny]

    @extend_schema(
        summary="تأیید کد و دریافت توکن",
        request=VerifyCodeSerializer,
        responses={
            200: UserSerializer,
            400: {"description": "خطا در تأیید کد، پیام خطا در پاسخ."}
        }
    )
    def post(self, request):
        serializer = VerifyCodeSerializer(data=request.data)
        if serializer.is_valid():
            mobile = serializer.validated_data['mobile']
            code = serializer.validated_data['code']
            auth_service = AuthService()
            user = auth_service.verify_code(mobile, code)
            tokens = auth_service.get_tokens_for_user(user)
            serializer = UserSerializer(user, context={'request': request})
            return self.standard_response(
                {"user": serializer.data, "tokens": tokens},
                status.HTTP_200_OK
            )
        return self.standard_response(serializer.errors, status.HTTP_400_BAD_REQUEST)

class ProfileCompletionView(StandardAPIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="بررسی کامل بودن پروفایل کاربر",
        responses={
            200: ProfileCompletionSerializer,
            401: {"description": "کاربر احراز هویت نشده است."}
        }
    )
    def get(self, request):
        profile_service = ProfileService()
        is_completed = profile_service.is_profile_completed(request.user)
        serializer = ProfileCompletionSerializer({"is_profile_completed": is_completed})
        return self.standard_response(serializer.data, status.HTTP_200_OK)


class RolesView(StandardAPIView):
    permission_classes = [IsOperatorOrAdmin]

    @extend_schema(
        summary="دریافت لیست نقش‌ها فقط با دسترسی ادمین",
        responses={
            200: {"description": "لیست نقش‌ها با موفقیت دریافت شد."},
            400: {"description": "خطا در درخواست، پیام خطا در پاسخ."},
            403: {"description": "عدم دسترسی به این عملیات."}
        }
    )
    def get(self, request):
        try:
            user_service = UserService()
            roles = user_service.get_roles()
            serializer = RoleSerializer(roles, many=True)
            return self.standard_response( serializer.data, status.HTTP_200_OK)
        except PermissionDenied as e:
            return self.standard_response(str(e), status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"Error in RolesView: {str(e)}")
            return self.standard_response("خطا در دریافت نقش ها", status.HTTP_400_BAD_REQUEST)


class GetUserView(StandardAPIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="دریافت اطلاعات پروفایل و موجودی کیف پول",
        responses={
            200: {
                "type": "object",
                "properties": {
                    "profile": ProfileSerializer,
                    "balances": WalletBalanceSerializer(many=True)
                }
            },
            401: {"description": "کاربر احراز هویت نشده است."}
        }
    )
    def get(self, request):
        # دریافت اطلاعات پروفایل
        profile_service = ProfileService()
        profile = profile_service.get_user(request.user)
        profile_data = ProfileSerializer(profile, context={'request': request}).data

        # دریافت موجودی کیف پول برای نقش‌های Customer و Collector
        wallet_service = WalletService()
        # فیلتر کردن نقش‌های Customer و Collector
        balances = wallet_service.get_user_balances(
            user=request.user
        )

        balance_data = WalletBalanceSerializer(balances, many=True).data

        # ترکیب داده‌های پروفایل و کیف پول
        response_data = {
            "profile": profile_data,
            "balances": balance_data
        }

        return self.standard_response(response_data, status.HTTP_200_OK)

class ProfileUpdateView(StandardAPIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="آپدیت پروفایل کاربر",
        request=ProfileSerializer,
        responses={
            200: UserSerializer,
            400: {"description": "خطا در داده‌های ارسالی."},
            401: {"description": "کاربر احراز هویت نشده است."}
        }
    )
    def patch(self, request):
        serializer = ProfileSerializer(
            instance=request.user.profile,
            data=request.data,
            partial=True,
            context={'request': request},
        )
        if serializer.is_valid():
            profile_service = ProfileService()
            first_name = serializer.validated_data.get('first_name')
            last_name = serializer.validated_data.get('last_name')
            customer_type = serializer.validated_data.get('customer_type')
            company_name = serializer.validated_data.get('company_name')
            user = profile_service.update_profile(
                user=request.user,
                first_name=first_name,
                last_name=last_name,
                customer_type=customer_type,
                company_name=company_name,
                profile_image=serializer.validated_data.get('profile_image'),
            )
            # ProfileService از آبجکت پروفایل جداگانه‌ای استفاده می‌کند؛ کش رابطه‌ی
            # one-to-one کاربر را تازه می‌کنیم تا تصویر در پاسخ همین درخواست هم دیده شود.
            request.user.profile.refresh_from_db()
            serializer = UserSerializer(user, context={'request': request})
            return self.standard_response(serializer.data, status.HTTP_200_OK)
        return self.standard_response(serializer.errors, status.HTTP_400_BAD_REQUEST)

class AddressCreateView(StandardAPIView):
    permission_classes = [IsAddressOwner]

    @extend_schema(
        summary="ایجاد آدرس جدید",
        request=AddressSerializer,
        responses={
            201: AddressSerializer,
            400: {"description": "خطا در داده‌های ارسالی."}
        }
    )
    def post(self, request):
        serializer = AddressSerializer(data=request.data)
        if serializer.is_valid():
            address_service = AddressService()
            address = address_service.create_address(
                user=request.user,
                name=serializer.validated_data['name'],
                address=serializer.validated_data['address'],
                alley=serializer.validated_data['alley'],
                plate=serializer.validated_data['plate'],
                latitude=serializer.validated_data['latitude'],
                longitude=serializer.validated_data['longitude'],
                is_default=serializer.validated_data.get('is_default', False)
            )
            serializer = AddressSerializer(address)
            return self.standard_response(serializer.data, status.HTTP_201_CREATED)
        return self.standard_response(serializer.errors, status.HTTP_400_BAD_REQUEST)

class AddressUpdateView(StandardAPIView):
    permission_classes = [IsAddressOwner]

    @extend_schema(
        summary="به‌روزرسانی آدرس",
        request=AddressSerializer,
        responses={
            200: AddressSerializer,
            400: {"description": "خطا در داده‌های ارسالی."}
        }
    )
    def patch(self, request, address_id):
        serializer = AddressSerializer(data=request.data, partial=True)
        if serializer.is_valid():
            address_service = AddressService()
            address = address_service.update_address(
                user=request.user,
                address_id=address_id,
                address_data=serializer.validated_data
            )
            serializer = AddressSerializer(address)
            return self.standard_response(serializer.data, status.HTTP_200_OK)
        return self.standard_response(serializer.errors, status.HTTP_400_BAD_REQUEST)

class AddressDeleteView(StandardAPIView):
    permission_classes = [IsAddressOwner]

    @extend_schema(
        summary="حذف آدرس",
        responses={
            204: None,
            400: {"description": "خطا در حذف آدرس."}
        }
    )
    def delete(self, request, address_id):
        address_service = AddressService()
        address_service.delete_address(user=request.user, address_id=address_id)
        return self.standard_response({}, status.HTTP_204_NO_CONTENT)

class UserAddressesView(StandardAPIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        service = AddressService()
        addresses = service.get_user_addresses(request.user)
        serializer = AddressSerializer(addresses, many=True)
        return self.standard_response(serializer.data, status.HTTP_200_OK)

class AllAddressesView(StandardAPIView):
    permission_classes = [IsOperatorOrAdmin]

    def get(self, request):
        service = AddressService()
        addresses = service.get_all_addresses_with_user_data(request.user)
        serializer = AddressWithUserSerializer(addresses, many=True)
        return self.standard_response(serializer.data, status.HTTP_200_OK)

class IsOwnerOrAdmin(BasePermission):
    """Permission for user to view their own data or admin to view any data."""
    def has_permission(self, request, view):
        return request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        return request.user.is_authenticated and (
            obj == request.user or IsSystemAdmin().has_permission(request, view)
        )

class SettleBalanceView(StandardAPIView):
    permission_classes = [IsSystemAdmin]

    def post(self, request):
        serializer = SettlementSerializer(data=request.data)
        if serializer.is_valid():
            wallet_service = WalletService()
            wallet = wallet_service.settle_balance(
                user=serializer.validated_data['user_id'],
                role=serializer.validated_data['role_id'],
                amount=serializer.validated_data['amount'],
                description=serializer.validated_data.get('description')
            )
            serializer = WalletBalanceSerializer(wallet)
            return self.standard_response(serializer.data, status.HTTP_200_OK)
        return self.standard_response(serializer.errors, status.HTTP_400_BAD_REQUEST)

class UserBalanceView(StandardAPIView):
    permission_classes = [IsOwnerOrOperatorOrAdmin]

    def get(self, request, user_id):
        user = CustomUser.objects.get(id=user_id)
        self.check_object_permissions(request, user)
        wallet_service = WalletService()
        balances = wallet_service.get_user_balances(user)
        serializer = WalletBalanceSerializer(balances, many=True)
        return self.standard_response(serializer.data, status.HTTP_200_OK)

class UserTransactionView(StandardAPIView):
    permission_classes = [IsOwnerOrOperatorOrAdmin]

    def get(self, request, user_id):
        role_id = request.query_params.get('role_id')
        user = CustomUser.objects.get(id=user_id)
        self.check_object_permissions(request, user)
        wallet_service = WalletService()
        role = Role.objects.get(id=role_id) if role_id else None
        transactions = wallet_service.get_user_transactions(user, role)
        total_debt = wallet_service.get_total_debt_by_user(user, role)  # محاسبه بدهی
        serializer = TransactionSerializer(transactions, many=True)
        response_data = {
            'transactions': serializer.data,
            'total_debt': str(total_debt)
        }
        return self.standard_response(response_data, status.HTTP_200_OK)

class UserListWithBalanceView(StandardAPIView):
    permission_classes = [IsOperatorOrAdmin]

    def get(self, request):
        role_id = request.query_params.get('role_id')
        search = request.query_params.get('search', '').strip()
        users = CustomUser.objects.all().select_related('profile').prefetch_related('walletbalance_set__role').order_by('-created_at')
        if role_id:
            Role.objects.get(id=role_id)  # Check role exists
            users = users.filter(profile__roles__id=role_id)
        if search:
            search_filter = Q()
            for search_term in digit_search_variants(search):
                search_filter |= (
                    Q(mobile__icontains=search_term)
                    | Q(profile__mobile__icontains=search_term)
                    | Q(profile__first_name__icontains=search_term)
                    | Q(profile__last_name__icontains=search_term)
                    | Q(profile__company_name__icontains=search_term)
                    | Q(profile__roles__name__icontains=search_term)
                )
            normalized_search = normalize_digits(search)
            if normalized_search.isdigit():
                search_filter |= Q(id=int(normalized_search))
            users = users.filter(search_filter).distinct()

        page_obj = paginate_queryset(request, users)
        users_for_response = page_obj.object_list if page_obj else users
        serializer = UserWithBalanceSerializer(users_for_response, many=True, context={'role_id': role_id})
        if page_obj:
            return paginated_success_response(serializer.data, page_obj)
        return self.standard_response(serializer.data, status.HTTP_200_OK)

class CreateUserView(StandardAPIView):
    permission_classes = [IsOperatorOrAdmin]

    def post(self, request):
        serializer = CreateUserSerializer(data=request.data)
        if serializer.is_valid():
            requested_roles = serializer.validated_data.get('role_ids', [])
            if (
                not IsSystemAdmin().has_permission(request, self)
                and any(role.name not in {'Customer', 'Collector'} for role in requested_roles)
            ):
                return self.standard_response(
                    {'message': 'اپراتور فقط می‌تواند مشتری یا جمع‌آوری‌کننده ایجاد کند.'},
                    status.HTTP_403_FORBIDDEN,
                )
            user_service = UserService()
            user = user_service.create_user_with_roles(
                mobile=serializer.validated_data['mobile'],
                first_name=serializer.validated_data.get('first_name'),
                last_name=serializer.validated_data.get('last_name'),
                customer_type=serializer.validated_data.get('customer_type'),
                company_name=serializer.validated_data.get('company_name'),
                roles=serializer.validated_data.get('role_ids', [])
            )
            serializer = UserSerializer(user, context={'request': request})
            return self.standard_response(serializer.data, status.HTTP_201_CREATED)
        return self.standard_response(serializer.errors, status.HTTP_400_BAD_REQUEST)

class RemoveRoleView(StandardAPIView):
    permission_classes = [IsSystemAdmin]

    def post(self, request):
        serializer = RemoveRoleSerializer(data=request.data)
        if serializer.is_valid():
            user_service = UserService()
            user_service.remove_role_from_user(
                user=serializer.validated_data['user_id'],
                role=serializer.validated_data['role_id']
            )
            return self.standard_response({"message": "نقش با موفقیت حذف شد."}, status.HTTP_200_OK)
        return self.standard_response(serializer.errors, status.HTTP_400_BAD_REQUEST)

class AssignRoleView(StandardAPIView):
    permission_classes = [IsSystemAdmin]

    def patch(self, request):
        serializer = AssignRoleSerializer(data=request.data)
        if serializer.is_valid():
            user_service = UserService()
            user_service.assign_role_to_user(
                user=serializer.validated_data['user_id'],
                role=serializer.validated_data['role_id']
            )
            return self.standard_response({"message": "نقش با موفقیت اضافه شد."}, status.HTTP_200_OK)
        return self.standard_response(serializer.errors, status.HTTP_400_BAD_REQUEST)


class AllTransactionsView(StandardAPIView):
    permission_classes = [IsOperatorOrAdmin]

    @extend_schema(
        summary="دریافت لیست تمام تراکنش‌ها و جمع بدهی‌ها",
        responses={
            200: {"description": "لیست تراکنش‌ها و جمع بدهی‌ها با موفقیت دریافت شد."},
            400: {"description": "خطا در درخواست، پیام خطا در پاسخ."},
            403: {"description": "عدم دسترسی به این عملیات."}
        }
    )
    def get(self, request):
        try:
            search = request.query_params.get('search', '').strip()
            wallet_service = WalletService()
            transactions = wallet_service.get_all_transactions()
            total_debt = wallet_service.get_total_debt()

            if search:
                search_filter = Q()
                for search_term in digit_search_variants(search):
                    search_filter |= (
                        Q(wallet_balance__user__mobile__icontains=search_term)
                        | Q(wallet_balance__user__profile__mobile__icontains=search_term)
                        | Q(wallet_balance__user__profile__first_name__icontains=search_term)
                        | Q(wallet_balance__user__profile__last_name__icontains=search_term)
                        | Q(wallet_balance__user__profile__company_name__icontains=search_term)
                        | Q(wallet_balance__role__name__icontains=search_term)
                        | Q(transaction_type__icontains=search_term)
                        | Q(description__icontains=search_term)
                    )
                normalized_search = normalize_digits(search)
                if normalized_search.isdigit():
                    search_filter |= Q(id=int(normalized_search))
                transactions = transactions.filter(search_filter).distinct()

            page_obj = paginate_queryset(request, transactions)
            transactions_for_response = page_obj.object_list if page_obj else transactions
            serializer = TransactionSerializer(transactions_for_response, many=True)
            response_data = {
                "transactions": serializer.data,
                "total_debt": str(total_debt),
            }
            if page_obj:
                return paginated_success_response(response_data, page_obj)
            return self.standard_response(response_data, status.HTTP_200_OK)
        except PermissionDenied as e:
            logger.error(f"Permission denied in AllTransactionsView: {str(e)}")
            return self.standard_response({"message": str(e)}, status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"Error in AllTransactionsView: {str(e)}")
            return self.standard_response({"message": "خطا در دریافت تراکنش‌ها."}, status.HTTP_400_BAD_REQUEST)
