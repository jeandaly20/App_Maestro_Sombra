from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('adaptations', '0001_initial'),
        ('materials', '0003_originalmaterial_record_status_subject_record_status_and_more'),
        ('students', '0003_student_record_status_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='curricularadaptation',
            name='record_status',
            field=models.CharField(choices=[('ACTIVE', 'Activo'), ('INACTIVE', 'Inactivo')], default='ACTIVE', max_length=8, verbose_name='estado del registro'),
        ),
        migrations.AddConstraint(
            model_name='curricularadaptation',
            constraint=models.CheckConstraint(condition=models.Q(('record_status__in', ['ACTIVE', 'INACTIVE'])), name='adaptation_record_status_valid'),
        ),
        migrations.AlterModelTable(
            name='curricularadaptation',
            table='trx_curricular_adaptation',
        ),
    ]
