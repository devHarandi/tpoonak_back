from apps.accounts.models import Profile,CustomUser
from rest_framework.exceptions import ValidationError

class ProfileService:
    """سرویس برای مدیریت پروفایل‌های کاربران."""

    def is_profile_completed(self, user) -> bool:
        """
        پروفایل کامل یعنی نام و نام خانوادگی داشته باشد و برای مشتری شرکتی
        نام شرکت هم تکمیل شده باشد.
        """
        try:
            profile = Profile.objects.get(user=user)
            has_name = bool(profile.first_name.strip() and profile.last_name.strip())
            has_company_name = (
                profile.customer_type != Profile.CUSTOMER_TYPE_COMPANY
                or bool((profile.company_name or '').strip())
            )
            return has_name and has_company_name
        except Profile.DoesNotExist:
            return False

    def get_user(self, user) -> bool:
        """
        بررسی می‌کند که آیا پروفایل کاربر کامل است یا نه.
        پروفایل کامل یعنی first_name و last_name غیرخالی باشند.
        """
        try:
            return Profile.objects.get(user=user)
        except Profile.DoesNotExist:
            return False

    def update_profile(
        self,
        user,
        first_name: str = None,
        last_name: str = None,
        company_name: str = None,
        customer_type: str = None,
        profile_image=None,
    ) -> CustomUser:
        """
        آپدیت پروفایل کاربر با نام، نوع مشتری، نام شرکت و تصویر پروفایل.
        فیلدها اختیاری هستند و فقط در صورت وجود آپدیت می‌شوند.
        """
        try:
            profile = Profile.objects.get(user=user)
            next_customer_type = customer_type or profile.customer_type
            next_company_name = (
                company_name if company_name is not None else profile.company_name
            ) or ''

            # سازگاری با کلاینت‌های قدیمی که هنوز گزینه نوع حساب را ارسال نمی‌کنند:
            # وجود نام شرکت در چنین درخواستی به‌عنوان حساب شرکتی در نظر گرفته می‌شود.
            if (
                customer_type is None
                and company_name is not None
                and next_customer_type == Profile.CUSTOMER_TYPE_INDIVIDUAL
                and next_company_name.strip()
            ):
                next_customer_type = Profile.CUSTOMER_TYPE_COMPANY

            if (
                next_customer_type == Profile.CUSTOMER_TYPE_COMPANY
                and not next_company_name.strip()
            ):
                raise ValidationError({
                    'company_name': 'نام شرکت برای مشتری شرکتی الزامی است.'
                })

            if first_name is not None:
                profile.first_name = first_name
            if last_name is not None:
                profile.last_name = last_name
            profile.customer_type = next_customer_type
            profile.company_name = (
                next_company_name.strip()
                if next_customer_type == Profile.CUSTOMER_TYPE_COMPANY
                else ''
            )
            if profile_image is not None:
                profile.profile_image = profile_image
            profile.save()
            return user
        except Profile.DoesNotExist:
            raise ValidationError("پروفایل برای این کاربر یافت نشد.")
