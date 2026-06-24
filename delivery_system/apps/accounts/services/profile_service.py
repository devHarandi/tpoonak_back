from apps.accounts.models import Profile,CustomUser
from rest_framework.exceptions import ValidationError

class ProfileService:
    """سرویس برای مدیریت پروفایل‌های کاربران."""

    def is_profile_completed(self, user) -> bool:
        """
        بررسی می‌کند که آیا پروفایل کاربر کامل است یا نه.
        پروفایل کامل یعنی first_name و last_name غیرخالی باشند.
        """
        try:
            profile = Profile.objects.get(user=user)
            return bool(profile.first_name and profile.last_name)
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

    def update_profile(self, user, first_name: str = None, last_name: str = None) -> CustomUser:
        """
        آپدیت پروفایل کاربر با first_name و last_name.
        فیلدها اختیاری هستند و فقط در صورت وجود آپدیت می‌شوند.
        """
        try:
            profile = Profile.objects.get(user=user)
            if first_name is not None:
                profile.first_name = first_name
            if last_name is not None:
                profile.last_name = last_name
            profile.save()
            return user
        except Profile.DoesNotExist:
            raise ValidationError("پروفایل برای این کاربر یافت نشد.")