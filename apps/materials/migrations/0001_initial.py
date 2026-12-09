import apps.materials.models
import django.core.validators
import django.db.models.deletion
import uuid
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Subject',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=60, unique=True, verbose_name='nombre')),
                ('code', models.CharField(help_text='Se usa en el código ADAP-MAT-…', max_length=3, unique=True, verbose_name='abreviatura')),
            ],
            options={
                'verbose_name': 'materia',
                'verbose_name_plural': 'materias',
                'ordering': ['name'],
            },
        ),
        migrations.CreateModel(
            name='OriginalMaterial',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('title', models.CharField(max_length=150, verbose_name='título')),
                ('topic', models.CharField(help_text='Ej.: El ciclo del agua. Da contexto a la IA.', max_length=150, verbose_name='tema')),
                ('input_type', models.CharField(choices=[('PHOTO', 'Foto del cuaderno o la pizarra'), ('PDF', 'PDF'), ('WORD', 'Word (.docx)'), ('TEXT', 'Texto escrito o pegado')], max_length=5, verbose_name='tipo de entrada')),
                ('file', models.FileField(blank=True, upload_to=apps.materials.models.material_path, validators=[django.core.validators.FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp', 'pdf', 'docx']), apps.materials.models.validate_size], verbose_name='archivo')),
                ('file_name', models.CharField(blank=True, max_length=255, verbose_name='nombre del archivo')),
                ('size_kb', models.PositiveIntegerField(blank=True, null=True, verbose_name='tamaño (KB)')),
                ('input_text', models.TextField(blank=True, verbose_name='texto ingresado')),
                ('status', models.CharField(choices=[('PENDING', 'Pendiente'), ('PROCESSING', 'Procesando'), ('PROCESSED', 'Procesado'), ('ERROR', 'Error')], default='PENDING', max_length=10, verbose_name='estado')),
                ('ai_analysis', models.JSONField(blank=True, null=True, verbose_name='análisis de la IA')),
                ('ai_error', models.TextField(blank=True, verbose_name='error de la IA')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='creado')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='actualizado')),
                ('teacher', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='materials', to=settings.AUTH_USER_MODEL, verbose_name='docente')),
                ('subject', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='materials', to='materials.subject', verbose_name='materia')),
            ],
            options={
                'verbose_name': 'material original',
                'verbose_name_plural': 'materiales originales',
                'ordering': ['-created_at'],
            },
        ),
        migrations.AddConstraint(
            model_name='originalmaterial',
            constraint=models.CheckConstraint(condition=models.Q(('status__in', ['PENDING', 'PROCESSING', 'PROCESSED', 'ERROR'])), name='material_status_valid'),
        ),
        migrations.AddConstraint(
            model_name='originalmaterial',
            constraint=models.CheckConstraint(condition=models.Q(('input_type__in', ['PHOTO', 'PDF', 'WORD', 'TEXT'])), name='material_input_type_valid'),
        ),
        migrations.AddConstraint(
            model_name='originalmaterial',
            constraint=models.CheckConstraint(condition=models.Q(models.Q(('input_type', 'TEXT'), models.Q(('input_text', ''), _negated=True)), models.Q(models.Q(('input_type', 'TEXT'), _negated=True), models.Q(('file', ''), _negated=True)), _connector='OR'), name='material_content_matches_type'),
        ),
    ]
