from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from datetime import timedelta
from django.utils import timezone
from django.core.exceptions import ValidationError


class CustomUserManager(BaseUserManager):
    def create_user(self, mobile: str, **extra_fields):
        if not mobile:
            raise ValueError("شماره موبایل الزامی است.")
        user = self.model(mobile=mobile, **extra_fields)
        user.save(using=self._db)

        # ایجاد پروفایل و تخصیص نقش Customer
        profile, created = Profile.objects.get_or_create(
            user=user,
            defaults={'mobile': mobile},
        )
        if not profile.mobile:
            profile.mobile = mobile
            profile.save(update_fields=['mobile'])
        customer_role, _ = Role.objects.get_or_create(name='Customer')
        profile.roles.add(customer_role)
        profile.save()

        return user

    def create_superuser(self, mobile: str, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(mobile, **extra_fields)


class CustomUser(AbstractBaseUser):
    mobile = models.CharField(max_length=15, unique=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = CustomUserManager()

    USERNAME_FIELD = 'mobile'

    def __str__(self):
        return self.mobile

    class Meta:
        verbose_name = "کاربر"
        verbose_name_plural = "کاربران"


class Role(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "نقش"
        verbose_name_plural = "نقش‌ها"


class Profile(models.Model):
    CUSTOMER_TYPE_INDIVIDUAL = 'individual'
    CUSTOMER_TYPE_COMPANY = 'company'
    CUSTOMER_TYPE_CHOICES = (
        (CUSTOMER_TYPE_INDIVIDUAL, 'کاربر خانگی'),
        (CUSTOMER_TYPE_COMPANY, 'شرکت'),
    )

    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    first_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100, blank=True)
    customer_type = models.CharField(
        max_length=20,
        choices=CUSTOMER_TYPE_CHOICES,
        default=CUSTOMER_TYPE_INDIVIDUAL,
        verbose_name="نوع مشتری",
    )
    company_name = models.CharField(max_length=150, blank=True, default='', verbose_name="نام شرکت")
    # تصویر اختیاری است؛ اما هر جمع‌آورنده‌ای که بخواهد می‌تواند آن را آپلود کند.
    profile_image = models.ImageField(
        upload_to='profile_images/',
        null=True,
        blank=True,
        verbose_name="تصویر پروفایل",
    )
    mobile = models.CharField(max_length=15)
    verified_phone = models.BooleanField(default=False)
    roles = models.ManyToManyField(Role)
    created_at = models.DateTimeField(auto_now_add=True)
    last_login = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    class Meta:
        verbose_name = "پروفایل"
        verbose_name_plural = "پروفایل‌ها"


class WalletBalance(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    balance = models.DecimalField(max_digits=15, decimal_places=2, default=0.00)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'role')
        verbose_name = "موجودی کیف پول"
        verbose_name_plural = "موجودی‌های کیف پول"

    def __str__(self):
        return f"{self.role.name} Wallet for {self.user.mobile}: {self.balance}"


class Transaction(models.Model):
    wallet_balance = models.ForeignKey(WalletBalance, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=15, decimal_places=2)
    transaction_type = models.CharField(
        max_length=20,
        choices=[('deposit', 'شارژ'), ('withdraw', 'برداشت'), ('payment', 'پرداخت')]
    )
    description = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.transaction_type} - {self.amount} for {self.wallet_balance}"

    class Meta:
        verbose_name = "تراکنش"
        verbose_name_plural = "تراکنش‌ها"


def validate_coordinates(value):
    if not (-90 <= value <= 90) and not (-180 <= value <= 180):
        raise ValidationError("مقدار مختصات نامعتبر است.")

class Address(models.Model):
    user = models.ForeignKey('CustomUser', on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    address = models.TextField()
    alley = models.TextField(default='')
    plate = models.TextField(default='')
    latitude = models.FloatField(validators=[validate_coordinates])
    longitude = models.FloatField(validators=[validate_coordinates])
    is_default = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if self.is_default:
            Address.objects.filter(user=self.user, is_default=True).exclude(id=self.id).update(is_default=False)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "آدرس"
        verbose_name_plural = "آدرس‌ها"

class VerificationCode(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    def is_valid(self):
        return timezone.now() <= self.expires_at

    def save(self, *args, **kwargs):
        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(minutes=5)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Code {self.code} for {self.user.mobile}"

    class Meta:
        verbose_name = "کد تأیید"
        verbose_name_plural = "کدهای تأیید"
