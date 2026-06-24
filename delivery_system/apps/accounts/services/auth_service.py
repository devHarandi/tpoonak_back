import random
from django.utils import timezone
from rest_framework_simplejwt.tokens import RefreshToken
from apps.accounts.models import VerificationCode, CustomUser ,Profile,Role
from rest_framework.exceptions import ValidationError
from datetime import timedelta
from django.db import connection
from django.db import transaction

class AuthService:
    """سرویس برای مدیریت احراز هویت و کدهای تأیید."""

    def generate_verification_code(self, user: CustomUser) -> str:
        """تولید و ذخیره کد تأیید چهار رقمی جدید برای کاربر."""
        code = f"{random.randint(1000, 9999)}"
        VerificationCode.objects.create(user=user, code=code)
        return code

    def verify_code(self, mobile: str, code: str) -> CustomUser:
        """تأیید کد و دریافت کاربر."""
        try:
            user = CustomUser.objects.get(mobile=mobile)
            verification = VerificationCode.objects.filter(user=user, code=code).order_by('-created_at').first()
            if not verification or not verification.is_valid():
                raise ValidationError("کد تأیید نامعتبر یا منقضی شده است.")
            profile, created = Profile.objects.get_or_create(user=user)
            profile.verified_phone = True
            profile.last_login = timezone.now()
            profile.save()

            # تخصیص نقش Customer اگه وجود نداشته باشه
            customer_role, _ = Role.objects.get_or_create(name='Customer')
            if not profile.roles.filter(id=customer_role.id).exists():
                # افزودن نقش به‌صورت دستی برای جلوگیری از ON CONFLICT
                with transaction.atomic():
                    with connection.cursor() as cursor:
                        cursor.execute(
                            "INSERT INTO accounts_profile_roles (profile_id, role_id) VALUES (%s, %s)",
                            [profile.id, customer_role.id]
                        )

            verification.delete()  # حذف کد بعد از تأیید
            return user
        except CustomUser.DoesNotExist:
            raise ValidationError("کاربر با این شماره موبایل یافت نشد.")
    def get_tokens_for_user(self, user: CustomUser) -> dict:
        """تولید توکن‌های JWT برای کاربر."""
        refresh = RefreshToken.for_user(user)
        return {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }

    def resend_code(self, mobile: str) -> str:
        """ارسال مجدد کد تأیید برای کاربر با محدودیت زمانی."""
        try:
            user = CustomUser.objects.get(mobile=mobile)
            latest_verification = VerificationCode.objects.filter(user=user).order_by('-created_at').first()
            if latest_verification:
                time_since_last_code = timezone.now() - latest_verification.created_at
                if time_since_last_code < timedelta(minutes=2):
                    raise ValidationError(
                        f"لطفاً {int(120 - time_since_last_code.total_seconds())} ثانیه دیگر صبر کنید.")
                if latest_verification.is_valid():
                    return latest_verification.code
            return self.generate_verification_code(user)
        except CustomUser.DoesNotExist:
            raise ValidationError("کاربر با این شماره موبایل یافت نشد.")
