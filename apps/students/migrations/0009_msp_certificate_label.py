from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('students', '0008_signed_consent'),
    ]

    operations = [
        migrations.AlterField(
            model_name='student',
            name='diagnosis_source',
            field=models.CharField(choices=[('UDAI_REPORT', 'Informe psicopedagógico de la UDAI'), ('MSP_CERTIFICATE', 'Certificado de calificación de discapacidad del MSP o cédula con la discapacidad registrada'), ('DECE_REPORT', 'Informe del DECE de la institución'), ('CLINICAL_REPORT', 'Diagnóstico clínico (neurólogo, psicólogo o psiquiatra)'), ('IN_EVALUATION', 'En proceso de evaluación (sin informe aún)')], default='IN_EVALUATION', max_length=16, verbose_name='respaldo del diagnóstico'),
        ),
    ]
