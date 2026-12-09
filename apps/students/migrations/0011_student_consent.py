import django.contrib.postgres.fields
import django.db.models.deletion
import uuid
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('students', '0010_pedagogical_profile'),
    ]

    operations = [
        migrations.CreateModel(
            name='StudentConsent',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('document_version', models.CharField(max_length=40, verbose_name='versión del documento')),
                ('authorized_on', models.DateField(verbose_name='fecha de autorización')),
                ('treatments', django.contrib.postgres.fields.ArrayField(base_field=models.CharField(choices=[('INTERNAL', 'Tratamiento interno para la gestión educativa'), ('AI_ADAPTATION', 'Envío a un proveedor de IA para generar adaptaciones (grado y NEE, con seudónimo)'), ('AI_PROFILE', 'Uso del perfil pedagógico (solo categorías) en solicitudes a un proveedor de IA')], max_length=20), size=None, verbose_name='tratamientos autorizados')),
                ('status', models.CharField(choices=[('ACTIVE', 'Vigente'), ('REVOKED', 'Revocada'), ('REPLACED', 'Reemplazada')], default='ACTIVE', max_length=8, verbose_name='estado')),
                ('revoked_at', models.DateTimeField(blank=True, null=True, verbose_name='revocada o reemplazada el')),
                ('signed_file', models.CharField(blank=True, editable=False, max_length=255, verbose_name='documento firmado (cifrado)')),
                ('signed_file_type', models.CharField(blank=True, choices=[('application/pdf', 'PDF'), ('image/jpeg', 'Imagen JPG'), ('image/png', 'Imagen PNG')], editable=False, max_length=20, verbose_name='tipo de archivo')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='creado')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='actualizado')),
                ('student', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='consents', to='students.student', verbose_name='estudiante')),
            ],
            options={
                'verbose_name': 'autorización del representante',
                'verbose_name_plural': 'autorizaciones del representante',
                'db_table': 'trx_student_consent',
                'ordering': ['-authorized_on', '-created_at'],
            },
        ),
        migrations.AddConstraint(
            model_name='studentconsent',
            constraint=models.CheckConstraint(condition=models.Q(('treatments__contained_by', ['INTERNAL', 'AI_ADAPTATION', 'AI_PROFILE'])), name='student_consent_treatments_valid'),
        ),
        migrations.AddConstraint(
            model_name='studentconsent',
            constraint=models.CheckConstraint(condition=models.Q(('treatments__len__gte', 1)), name='student_consent_has_treatment'),
        ),
        migrations.AddConstraint(
            model_name='studentconsent',
            constraint=models.CheckConstraint(condition=models.Q(('status__in', ['ACTIVE', 'REVOKED', 'REPLACED'])), name='student_consent_status_valid'),
        ),
        migrations.AddConstraint(
            model_name='studentconsent',
            constraint=models.CheckConstraint(condition=models.Q(models.Q(('revoked_at__isnull', True), ('status', 'ACTIVE')), models.Q(models.Q(('status', 'ACTIVE'), _negated=True), ('revoked_at__isnull', False)), _connector='OR'), name='student_consent_revocation_dated'),
        ),
    ]
