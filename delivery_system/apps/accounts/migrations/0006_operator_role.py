from django.db import migrations


def create_operator_role(apps, schema_editor):
    Role = apps.get_model('accounts', 'Role')
    Role.objects.get_or_create(name='Operator')


def remove_operator_role(apps, schema_editor):
    Role = apps.get_model('accounts', 'Role')
    Role.objects.filter(name='Operator').delete()


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0005_profile_customer_type_profile_image'),
    ]

    operations = [
        migrations.RunPython(create_operator_role, remove_operator_role),
    ]
