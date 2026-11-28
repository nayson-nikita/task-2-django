from django.db import migrations, models


def normalize_statuses(apps, schema_editor):
    DesignRequest = apps.get_model('main', 'DesignRequest')
    DesignRequest.objects.filter(status='complited').update(status='completed')


def denormalize_statuses(apps, schema_editor):
    DesignRequest = apps.get_model('main', 'DesignRequest')
    DesignRequest.objects.filter(status='completed').update(status='complited')


class Migration(migrations.Migration):
    dependencies = [
        ('main', '0003_alter_designrequest_status'),
    ]

    operations = [
        migrations.AlterField(
            model_name='designrequest',
            name='status',
            field=models.CharField(
                choices=[('new', 'Новая'), ('in_progress', 'Принято в работу'), ('completed', 'Выполнено')],
                default='new',
                max_length=20,
            ),
        ),
        migrations.RunPython(normalize_statuses, denormalize_statuses),
    ]
