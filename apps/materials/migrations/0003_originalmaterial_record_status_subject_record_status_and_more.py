from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('materials', '0002_load_subjects'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name='originalmaterial',
            name='record_status',
            field=models.CharField(choices=[('ACTIVE', 'Activo'), ('INACTIVE', 'Inactivo')], default='ACTIVE', max_length=8, verbose_name='estado del registro'),
        ),
        migrations.AddField(
            model_name='subject',
            name='record_status',
            field=models.CharField(choices=[('ACTIVE', 'Activo'), ('INACTIVE', 'Inactivo')], default='ACTIVE', max_length=8, verbose_name='estado del registro'),
        ),
        migrations.AddConstraint(
            model_name='originalmaterial',
            constraint=models.CheckConstraint(condition=models.Q(('record_status__in', ['ACTIVE', 'INACTIVE'])), name='material_record_status_valid'),
        ),
        migrations.AddConstraint(
            model_name='subject',
            constraint=models.CheckConstraint(condition=models.Q(('record_status__in', ['ACTIVE', 'INACTIVE'])), name='subject_record_status_valid'),
        ),
        migrations.AlterModelTable(
            name='originalmaterial',
            table='trx_original_material',
        ),
        migrations.AlterModelTable(
            name='subject',
            table='cat_subject',
        ),
    ]
