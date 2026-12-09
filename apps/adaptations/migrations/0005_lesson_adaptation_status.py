from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('adaptations', '0004_adaptation_conditions'),
        ('students', '0007_document_check'),
    ]

    operations = [
        migrations.AddField(
            model_name='lessonadaptation',
            name='status',
            field=models.CharField(choices=[('IN_REVIEW', 'En revisión'), ('APPROVED', 'Aprobada'), ('EXPORTED', 'Exportada')], default='IN_REVIEW', max_length=12, verbose_name='estado'),
        ),
        migrations.AddConstraint(
            model_name='lessonadaptation',
            constraint=models.CheckConstraint(condition=models.Q(('status__in', ['IN_REVIEW', 'APPROVED', 'EXPORTED'])), name='lesson_adaptation_status_valid'),
        ),
    ]
