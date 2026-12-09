import apps.adaptations.models
import django.contrib.postgres.fields
import django.db.models.deletion
import uuid
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ('materials', '0001_initial'),
        ('students', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='CurricularAdaptation',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('code', models.CharField(editable=False, max_length=20, unique=True, verbose_name='código')),
                ('version', models.PositiveSmallIntegerField(default=1, verbose_name='versión')),
                ('condition', models.CharField(choices=[('DYSLEXIA', 'DEA: Dislexia'), ('DYSCALCULIA', 'DEA: Discalculia'), ('ADHD', 'TDAH'), ('ASD', 'Trastorno del Espectro Autista (TEA)'), ('ID_MILD', 'Discapacidad intelectual leve'), ('ID_MODERATE', 'Discapacidad intelectual moderada')], max_length=20, verbose_name='condición')),
                ('title', models.CharField(max_length=150, verbose_name='título')),
                ('description', models.TextField(blank=True, verbose_name='descripción')),
                ('applied_adjustments', django.contrib.postgres.fields.ArrayField(base_field=models.CharField(choices=[('ACCESSIBLE_FONT', 'Fuente accesible y silabeo'), ('SEGMENTATION', 'Segmentación de enunciados'), ('VISUAL_SUPPORT', 'Apoyo visual (barras, diagramas)'), ('STEP_SEQUENCE', 'Secuencia paso a paso'), ('EASY_READ', 'Lectura fácil'), ('FEWER_DISTRACTIONS', 'Reducción de estímulos distractores'), ('HIGH_CONTRAST', 'Alto contraste')], max_length=20), blank=True, default=list, size=None, verbose_name='ajustes DUA aplicados')),
                ('color_filter', models.CharField(choices=[('NONE', 'Sin filtro'), ('CREAM', 'Crema'), ('BLUE', 'Azul claro'), ('GREEN', 'Verde suave')], default='NONE', max_length=10, verbose_name='filtro cromático')),
                ('content', models.JSONField(verbose_name='contenido')),
                ('status', models.CharField(choices=[('IN_REVIEW', 'En revisión'), ('APPROVED', 'Aprobada'), ('EXPORTED', 'Exportada')], default='IN_REVIEW', max_length=12, verbose_name='estado')),
                ('pdf', models.FileField(blank=True, upload_to=apps.adaptations.models.pdf_path, verbose_name='PDF')),
                ('ai_model', models.CharField(blank=True, max_length=50, verbose_name='modelo de IA')),
                ('generation_time_sec', models.PositiveIntegerField(blank=True, null=True, verbose_name='tiempo de generación (s)')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='creado')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='actualizado')),
                ('material', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='adaptations', to='materials.originalmaterial', verbose_name='material original')),
                ('source_adaptation', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='regenerations', to='adaptations.curricularadaptation', verbose_name='versión de origen')),
                ('student', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='adaptations', to='students.student', verbose_name='estudiante')),
            ],
            options={
                'verbose_name': 'adaptación curricular',
                'verbose_name_plural': 'adaptaciones curriculares',
                'ordering': ['-created_at'],
            },
        ),
        migrations.AddConstraint(
            model_name='curricularadaptation',
            constraint=models.CheckConstraint(condition=models.Q(('condition__in', ['DYSLEXIA', 'DYSCALCULIA', 'ADHD', 'ASD', 'ID_MILD', 'ID_MODERATE'])), name='adaptation_condition_valid'),
        ),
        migrations.AddConstraint(
            model_name='curricularadaptation',
            constraint=models.CheckConstraint(condition=models.Q(('status__in', ['IN_REVIEW', 'APPROVED', 'EXPORTED'])), name='adaptation_status_valid'),
        ),
        migrations.AddConstraint(
            model_name='curricularadaptation',
            constraint=models.CheckConstraint(condition=models.Q(('applied_adjustments__contained_by', ['ACCESSIBLE_FONT', 'SEGMENTATION', 'VISUAL_SUPPORT', 'STEP_SEQUENCE', 'EASY_READ', 'FEWER_DISTRACTIONS', 'HIGH_CONTRAST'])), name='adaptation_adjustments_valid'),
        ),
        migrations.AddConstraint(
            model_name='curricularadaptation',
            constraint=models.CheckConstraint(condition=models.Q(('color_filter__in', ['NONE', 'CREAM', 'BLUE', 'GREEN'])), name='adaptation_color_filter_valid'),
        ),
        migrations.AddConstraint(
            model_name='curricularadaptation',
            constraint=models.CheckConstraint(condition=models.Q(('version__gte', 1)), name='adaptation_version_positive'),
        ),
        migrations.AddConstraint(
            model_name='curricularadaptation',
            constraint=models.CheckConstraint(condition=models.Q(('source_adaptation', models.F('id')), _negated=True), name='adaptation_source_not_self'),
        ),
        migrations.AddConstraint(
            model_name='curricularadaptation',
            constraint=models.UniqueConstraint(fields=('material', 'student', 'condition', 'version'), name='adaptation_version_unique'),
        ),
    ]
