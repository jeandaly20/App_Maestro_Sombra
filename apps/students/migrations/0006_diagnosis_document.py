from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('students', '0005_diagnosis_backing'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name='student',
            name='diagnosis_consent_at',
            field=models.DateTimeField(blank=True, editable=False, null=True, verbose_name='autorización del representante'),
        ),
        migrations.AddField(
            model_name='student',
            name='diagnosis_file',
            field=models.CharField(blank=True, editable=False, max_length=255, verbose_name='documento de respaldo (cifrado)'),
        ),
        migrations.AddField(
            model_name='student',
            name='diagnosis_file_type',
            field=models.CharField(blank=True, choices=[('application/pdf', 'PDF'), ('image/jpeg', 'Imagen JPG'), ('image/png', 'Imagen PNG')], editable=False, max_length=20, verbose_name='tipo de archivo'),
        ),
        migrations.AddConstraint(
            model_name='student',
            constraint=models.CheckConstraint(condition=models.Q(('diagnosis_file', ''), ('diagnosis_consent_at__isnull', False), _connector='OR'), name='student_document_has_consent'),
        ),
        migrations.AddConstraint(
            model_name='student',
            constraint=models.CheckConstraint(condition=models.Q(('diagnosis_file', ''), models.Q(('diagnosis_source', 'IN_EVALUATION'), _negated=True), _connector='OR'), name='student_document_needs_source'),
        ),
        migrations.AddConstraint(
            model_name='student',
            constraint=models.CheckConstraint(condition=models.Q(('diagnosis_file_type', ''), ('diagnosis_file_type__in', ['application/pdf', 'image/jpeg', 'image/png']), _connector='OR'), name='student_document_type_valid'),
        ),
    ]
