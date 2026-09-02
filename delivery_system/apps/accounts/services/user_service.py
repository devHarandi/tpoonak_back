from apps.accounts.models import CustomUser, Profile, Role
from rest_framework.exceptions import ValidationError
from django.db import transaction, IntegrityError
from typing import List
from utils.middleware import logger


class UserService:
    """سرویس برای مدیریت کاربران و پروفایل‌ها."""

    def get_or_create_user_by_mobile(self, mobile: str) -> CustomUser:
        """دریافت یا ایجاد کاربر بر اساس شماره موبایل."""
        try:
            user = CustomUser.objects.get(mobile=mobile)
            return user
        except CustomUser.DoesNotExist:
            user = CustomUser.objects.create(mobile=mobile)
            Profile.objects.create(user=user, mobile=mobile)
            return user

    def get_roles(self) -> List[Role]:
        """دریافت لیست تمام نقش‌ها."""
        try:
            roles = Role.objects.all()
            return roles
        except Exception as e:
            logger.error(f"Error in get_roles: {str(e)}")
            return []


    def assign_roles(self, user: CustomUser, role_names: List[str]) -> None:
        """تخصیص نقش‌ها به کاربر."""
        roles = Role.objects.filter(name__in=role_names)
        if not roles.exists():
            raise ValidationError("نقش‌های مشخص‌شده وجود ندارند.")
        user.profile.roles.set(roles)

    @transaction.atomic
    def create_user_with_roles(
        self,
        mobile,
        first_name,
        last_name,
        roles,
        company_name=None,
        customer_type=Profile.CUSTOMER_TYPE_INDIVIDUAL,
    ):
        """ایجاد کاربر جدید با نقش‌های مشخص."""
        company_name = (company_name or '').strip()
        if (
            customer_type == Profile.CUSTOMER_TYPE_COMPANY
            and not company_name
        ):
            raise ValidationError({'company_name': 'نام شرکت برای مشتری شرکتی الزامی است.'})

        user = CustomUser.objects.create_user(mobile=mobile)
        profile = Profile.objects.get(user=user)
        profile.first_name = first_name or ''
        profile.last_name = last_name or ''
        profile.customer_type = customer_type
        profile.company_name = company_name if customer_type == Profile.CUSTOMER_TYPE_COMPANY else ''
        profile.mobile = mobile
        profile.save()

        # اضافه کردن نقش‌های مشخص‌شده
        if roles:
            profile.roles.add(*roles)

        # اطمینان از وجود نقش Customer
        customer_role, _ = Role.objects.get_or_create(name='Customer')
        if not profile.roles.filter(id=customer_role.id).exists():
            profile.roles.add(customer_role)

        print(f"Created user {mobile} with roles: {[role.name for role in profile.roles.all()]}")
        return user

    def get_users_with_collector_role(self) -> None:
        """دریافت و چاپ لیست کاربران با نقش collector برای دیباگ."""
        try:
            # دریافت نقش Collector
            collector_role = Role.objects.get(name='Collector')
            # دریافت پروفایل‌هایی که نقش Collector دارند
            profiles = Profile.objects.filter(roles=collector_role)

            # چاپ تعداد کاربران برای دیباگ
            print(f"Users with 'Collector' role (Total: {profiles.count()}):")
            if profiles.count() == 0:
                print("No users found with 'Collector' role.")
                logger.warning("No users found with 'Collector' role.")
            else:
                for profile in profiles:
                    user = profile.user
                    roles = [role.name for role in profile.roles.all()]
                    print(f"User: {user.mobile}, Name: {profile.first_name} {profile.last_name}, Roles: {roles}")

            return list(profiles)
        except Role.DoesNotExist:
            print("Error: Role 'collector' does not exist.")
        except Exception as e:
            print(f"Error in get_users_with_collector_role: {str(e)}")
            logger.error(f"Error in get_users_with_collector_role: {str(e)}")

    @transaction.atomic
    def remove_role_from_user(self, user, role):
        """حذف نقش از کاربر."""
        try:
            profile = Profile.objects.get(user=user)
            if not profile.roles.filter(id=role.id).exists():
                raise ValidationError(f"کاربر نقش {role.name} را ندارد.")
            profile.roles.remove(role)
        except Profile.DoesNotExist:
            raise ValidationError("پروفایل کاربر یافت نشد.")

    @transaction.atomic
    def assign_role_to_user(self, user, role):
        """تخصیص نقش به کاربر."""
        try:
            profile = Profile.objects.get(user=user)
            # Remove the exists() check to eliminate race conditions; rely on DB integrity
            profile.roles.through.objects.create(profile=profile, role=role)
        except Profile.DoesNotExist:
            raise ValidationError("پروفایل کاربر یافت نشد.")
        except IntegrityError:
            raise ValidationError(f"کاربر قبلاً نقش {role.name} را دارد.")
