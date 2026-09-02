from django.db import migrations, models


def infer_company_profiles(apps, schema_editor):
    Profile = apps.get_model('accounts', 'Profile')
    Profile.objects.exclude(company_name='').exclude(company_name__isnull=True).update(
        customer_type='company'
    )


def reset_customer_type(apps, schema_editor):
    Profile = apps.get_model('accounts', 'Profile')
    Profile.objects.all().update(customer_type='individual')


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0004_profile_company_name'),
    ]

    operations = [
        migrations.AddField(
            model_name='profile',
            name='customer_type',
            field=models.CharField(
                choices=[('individual', 'کاربر خانگی'), ('company', 'شرکت')],
                default='individual',
                max_length=20,
                verbose_name='نوع مشتری',
            ),
        ),
        migrations.AddField(
            model_name='profile',
            name='profile_image',
            field=models.ImageField(
                blank=True,
                null=True,
                upload_to='profile_images/',
                verbose_name='تصویر پروفایل',
            ),
        ),
        migrations.RunPython(infer_company_profiles, reset_customer_type),
    ]
