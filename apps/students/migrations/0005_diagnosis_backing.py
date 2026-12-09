import apps.core.fields
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('students', '0004_trigger_active_students'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name='student',
            name='diagnosis_date',
            field=models.DateField(blank=True, null=True, verbose_name='fecha del informe'),
        ),
        migrations.AddField(
            model_name='student',
            name='diagnosis_reference',
            field=apps.core.fields.EncryptedTextField(blank=True, help_text='Opcional. Se guarda cifrado.', verbose_name='número o código del documento'),
        ),
        migrations.AddField(
            model_name='student',
            name='diagnosis_source',
            field=models.CharField(choices=[('UDAI_REPORT', 'Informe psicopedagógico de la UDAI'), ('MSP_CERTIFICATE', 'Certificado o carné de discapacidad del MSP'), ('DECE_REPORT', 'Informe del DECE de la institución'), ('CLINICAL_REPORT', 'Diagnóstico clínico (neurólogo, psicólogo o psiquiatra)'), ('IN_EVALUATION', 'En proceso de evaluación (sin informe aún)')], default='IN_EVALUATION', max_length=16, verbose_name='respaldo del diagnóstico'),
        ),
        migrations.AddConstraint(
            model_name='student',
            constraint=models.CheckConstraint(condition=models.Q(('conditions__overlap', ['DYSLEXIA', 'DYSCALCULIA']), ('conditions__overlap', ['ID_MILD', 'ID_MODERATE']), _negated=True), name='student_no_learning_disorder_with_id'),
        ),
        migrations.AddConstraint(
            model_name='student',
            constraint=models.CheckConstraint(condition=models.Q(('conditions__contains', ['ID_MILD', 'ID_MODERATE']), _negated=True), name='student_single_id_level'),
        ),
        migrations.AddConstraint(
            model_name='student',
            constraint=models.CheckConstraint(condition=models.Q(('diagnosis_source__in', ['UDAI_REPORT', 'MSP_CERTIFICATE', 'DECE_REPORT', 'CLINICAL_REPORT', 'IN_EVALUATION'])), name='student_diagnosis_source_valid'),
        ),
        migrations.AddConstraint(
            model_name='student',
            constraint=models.CheckConstraint(condition=models.Q(('diagnosis_source', 'IN_EVALUATION'), ('diagnosis_date__isnull', False), _connector='OR'), name='student_diagnosis_has_date'),
        ),
    ]
