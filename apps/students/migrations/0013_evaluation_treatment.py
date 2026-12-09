import django.contrib.postgres.fields
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('students', '0012_existing_consents'),
    ]

    operations = [
        migrations.RemoveConstraint(
            model_name='studentconsent',
            name='student_consent_treatments_valid',
        ),
        migrations.AlterField(
            model_name='studentconsent',
            name='treatments',
            field=django.contrib.postgres.fields.ArrayField(base_field=models.CharField(choices=[('INTERNAL', 'Tratamiento interno para la gestión educativa'), ('AI_ADAPTATION', 'Envío a un proveedor de IA para generar adaptaciones (grado y NEE, con seudónimo)'), ('AI_PROFILE', 'Uso del perfil pedagógico (solo categorías) en solicitudes a un proveedor de IA'), ('AI_EVALUATION', 'Tratamiento externo de datos de evaluación mediante IA (solo indicadores estructurados, nunca observaciones)')], max_length=20), size=None, verbose_name='tratamientos autorizados'),
        ),
        migrations.AddConstraint(
            model_name='studentconsent',
            constraint=models.CheckConstraint(condition=models.Q(('treatments__contained_by', ['INTERNAL', 'AI_ADAPTATION', 'AI_PROFILE', 'AI_EVALUATION'])), name='student_consent_treatments_valid'),
        ),
    ]
