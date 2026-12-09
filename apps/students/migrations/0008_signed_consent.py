from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('students', '0007_document_check'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name='student',
            name='consent_file',
            field=models.CharField(blank=True, editable=False, max_length=255, verbose_name='autorización firmada (cifrada)'),
        ),
        migrations.AddField(
            model_name='student',
            name='consent_file_type',
            field=models.CharField(blank=True, choices=[('application/pdf', 'PDF'), ('image/jpeg', 'Imagen JPG'), ('image/png', 'Imagen PNG')], editable=False, max_length=20, verbose_name='tipo de archivo de la autorización'),
        ),
        migrations.AddConstraint(
            model_name='student',
            constraint=models.CheckConstraint(condition=models.Q(('consent_file', ''), models.Q(('consent_file_type__in', ['application/pdf', 'image/jpeg', 'image/png']), ('diagnosis_consent_at__isnull', False)), _connector='OR'), name='student_consent_file_valid'),
        ),
    ]
