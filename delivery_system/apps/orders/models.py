from django.db import models
from django.conf import settings
from apps.carriers.models import CarrierType
from apps.packages.models import Package
from apps.accounts.models import Address
from apps.accounts.models import CustomUser

class VehicleType(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="نوع ناوگان")
    description = models.TextField(null=True, blank=True, verbose_name="توضیحات")
    image = models.ImageField(upload_to='vehicle_types/', null=True, blank=True, verbose_name="تصویر ناوگان")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "نوع ناوگان"
        verbose_name_plural = "انواع ناوگان"

class Order(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='orders')
    carrier_type = models.ForeignKey(CarrierType, on_delete=models.SET_NULL, null=True)
    vehicle_type = models.ForeignKey(VehicleType, on_delete=models.SET_NULL, null=True, verbose_name="نوع ناوگان")
    address = models.ForeignKey(Address, on_delete=models.SET_NULL, null=True)
    carrier = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='collected_orders')
    is_same_day_delivery = models.BooleanField(default=False)
    is_in_person_pickup = models.BooleanField(default=False, verbose_name="مراجعه حضوری")
    total_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0.00, verbose_name="مبلغ کل سفارش")
    status = models.CharField(
        max_length=50,
        choices=[
            ('pending', 'ثبت درخواست'),
            ('collected', 'تأیید جمع‌آوری'),
            ('transferred_to_tipax', 'جمع آوری شده'),
            ('delivered', 'تحویل به نمایندگی'),
            ('cancelled', 'لغو شده')
        ],
        default='pending'
    )
    payment_status = models.CharField(
        max_length=50,
        choices=[
            ('unpaid', 'تسویه نشده'),
            ('paid', 'پرداخت شده'),
            ('settled', 'تسویه با سایت')
        ],
        default='unpaid'
    )
    description = models.TextField(null=True, blank=True)
    carrier_type_text = models.CharField(max_length=255, blank=True, null=True, verbose_name="نام شرکت پستی")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    collected_at = models.DateTimeField(null=True, blank=True, verbose_name="زمان تأیید جمع‌آوری")

    def __str__(self):
        return f"Order {self.id} by {self.user.mobile}"

    class Meta:
        verbose_name = "سفارش"
        verbose_name_plural = "سفارش‌ها"

class OrderPackage(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='packages')
    package = models.ForeignKey(Package, on_delete=models.SET_NULL, null=True)
    quantity = models.PositiveIntegerField()
    packaging_quantity = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.quantity} x {self.package.name} for Order {self.order.id}"

    class Meta:
        verbose_name = "جزئیات بسته سفارش"
        verbose_name_plural = "جزئیات بسته‌های سفارش"

class OrderImage(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='order_images/')
    uploaded_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image for Order {self.order.id} uploaded by {self.uploaded_by.mobile if self.uploaded_by else 'Unknown'}"

    class Meta:
        verbose_name = "تصویر سفارش"
        verbose_name_plural = "تصاویر سفارش"


class SystemSettings(models.Model):
    can_create_order = models.BooleanField(default=True, verbose_name="امکان ثبت سفارش")
    image_slide1 = models.ImageField(upload_to='slides/', null=True, blank=True, verbose_name="تصویر اسلایدر 1")
    image_slide2 = models.ImageField(upload_to='slides/', null=True, blank=True, verbose_name="تصویر اسلایدر 2")
    image_slide3 = models.ImageField(upload_to='slides/', null=True, blank=True, verbose_name="تصویر اسلایدر 3")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="زمان ایجاد")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="زمان به‌روزرسانی")

    class Meta:
        verbose_name = "تنظیمات سیستم"
        verbose_name_plural = "تنظیمات سیستم"

    def __str__(self):
        return f"تنظیمات سیستم - امکان سفارش: {self.can_create_order}"