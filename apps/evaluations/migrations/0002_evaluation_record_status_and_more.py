from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('adaptations', '0002_curricularadaptation_record_status_and_more'),
        ('evaluations', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='evaluation',
            name='record_status',
            field=models.CharField(choices=[('ACTIVE', 'Activo'), ('INACTIVE', 'Inactivo')], default='ACTIVE', max_length=8, verbose_name='estado del registro'),
        ),
        migrations.AddConstraint(
            model_name='evaluation',
            constraint=models.CheckConstraint(condition=models.Q(('record_status__in', ['ACTIVE', 'INACTIVE'])), name='evaluation_record_status_valid'),
        ),
        migrations.AlterModelTable(
            name='evaluation',
            table='trx_evaluation',
        ),
    ]
