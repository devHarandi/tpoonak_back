from django.core.management.base import BaseCommand
from apps.accounts.models import CustomUser, Profile, Role
from apps.orders.models import VehicleType, SystemSettings
from django.db import transaction

class Command(BaseCommand):
    help = "Seed initial data for roles, specific users with Admin and Collector roles, and vehicle types."

    def handle(self, *args, **kwargs):

        # بررسی اینکه آیا رکوردی وجود داره یا نه
        if SystemSettings.objects.exists():
            self.stdout.write(self.style.WARNING('رکورد تنظیمات سیستمی قبلاً وجود دارد. Seeder متوقف شد.'))
            return

        try:
            # ایجاد یک رکورد جدید
            settings = SystemSettings.objects.create(
                can_create_order=True,
                image_slide1=None,  # اگر فایل تصویری دارید، مسیر رو مشخص کنید
                image_slide2=None,
                image_slide3=None
            )

            # اختیاری: اگر فایل‌های تصویری نمونه دارید، می‌تونید اضافه کنید
            # مثلاً اگر فایل‌های نمونه در پوشه پروژه دارید:
            # base_path = os.path.join(settings.MEDIA_ROOT, 'slides')
            # image_path1 = os.path.join(base_path, 'sample1.jpg')
            # if os.path.exists(image_path1):
            #     with open(image_path1, 'rb') as f:
            #         settings.image_slide1.save('sample1.jpg', File(f))
            # settings.save()

            self.stdout.write(self.style.SUCCESS('رکورد تنظیمات سیستمی با موفقیت ایجاد شد.'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'خطا در ایجاد رکورد تنظیمات: {str(e)}'))

        # Step 1: Create roles
        roles = ['Customer', 'Collector', 'Admin', 'Operator']
        for role_name in roles:
            role, created = Role.objects.get_or_create(name=role_name)
            if created:
                self.stdout.write(self.style.SUCCESS(f"Role '{role_name}' created successfully."))
            else:
                self.stdout.write(self.style.WARNING(f"Role '{role_name}' already exists."))

        # Step 2: Create or update specific users
        users_data = [
            {'mobile': '09125949514'},
            {'mobile': '09128134229'},
        ]

        for user_data in users_data:
            mobile = user_data['mobile']
            try:
                user = CustomUser.objects.get(mobile=mobile)
                self.stdout.write(self.style.WARNING(f"User with mobile '{mobile}' already exists."))
            except CustomUser.DoesNotExist:
                user = CustomUser.objects.create(mobile=mobile)
                Profile.objects.create(user=user, mobile=mobile)
                self.stdout.write(self.style.SUCCESS(f"User with mobile '{mobile}' created successfully."))

            # Step 3: Assign Admin and Collector roles manually
            profile = Profile.objects.get(user=user)
            admin_role = Role.objects.get(name='Admin')
            collector_role = Role.objects.get(name='Collector')

            with transaction.atomic():
                # Assign Admin role if not already assigned
                if not profile.roles.filter(id=admin_role.id).exists():
                    profile.roles.through.objects.create(profile=profile, role=admin_role)
                    self.stdout.write(self.style.SUCCESS(f"Assigned 'Admin' role to user '{mobile}'."))
                else:
                    self.stdout.write(self.style.WARNING(f"User '{mobile}' already has 'Admin' role."))

                # Assign Collector role if not already assigned
                if not profile.roles.filter(id=collector_role.id).exists():
                    profile.roles.through.objects.create(profile=profile, role=collector_role)
                    self.stdout.write(self.style.SUCCESS(f"Assigned 'Collector' role to user '{mobile}'."))
                else:
                    self.stdout.write(self.style.WARNING(f"User '{mobile}' already has 'Collector' role."))

        # Step 4: Seed vehicle types
        vehicle_types_data = [
            {'name': 'موتور', 'description': 'مناسب برای بسته‌های کوچک و تحویل سریع در شهر',"image":""},
            {'name': 'وانت', 'description': 'مناسب برای بسته‌های بزرگ و حجیم'},
        ]

        for vehicle_type_data in vehicle_types_data:
            name = vehicle_type_data['name']
            description = vehicle_type_data['description']

            with transaction.atomic():
                # Create or get vehicle type
                vehicle_type, created = VehicleType.objects.get_or_create(
                    name=name,
                    defaults={'description': description}
                )
                if created:
                    self.stdout.write(self.style.SUCCESS(f"Vehicle type '{name}' created successfully."))
                else:
                    self.stdout.write(self.style.WARNING(f"Vehicle type '{name}' already exists."))
                    # Update description if it exists
                    if vehicle_type.description != description:
                        vehicle_type.description = description
                        vehicle_type.save()
                        self.stdout.write(self.style.SUCCESS(f"Updated description for vehicle type '{name}'."))
