import apps.adaptations.models
import django.db.models.deletion
import uuid
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('adaptations', '0002_curricularadaptation_record_status_and_more'),
        ('materials', '0003_originalmaterial_record_status_subject_record_status_and_more'),
        ('students', '0007_document_check'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='LessonPlan',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('plan_file', models.FileField(upload_to=apps.adaptations.models.lesson_plan_path, verbose_name='planificación (Excel)')),
                ('plan_file_name', models.CharField(blank=True, max_length=255, verbose_name='nombre del archivo')),
                ('guide_file', models.FileField(blank=True, upload_to=apps.adaptations.models.lesson_guide_path, verbose_name='guía del docente')),
                ('sheet', models.CharField(blank=True, max_length=100, verbose_name='hoja')),
                ('session_row', models.PositiveIntegerField(default=0, verbose_name='fila de la sesión')),
                ('session_label', models.CharField(blank=True, max_length=100, verbose_name='sesión')),
                ('title', models.CharField(blank=True, max_length=150, verbose_name='título de la clase')),
                ('session_text', models.TextField(blank=True, verbose_name='texto de la sesión (sin datos personales)')),
                ('analysis', models.JSONField(blank=True, null=True, verbose_name='análisis de la IA')),
                ('status', models.CharField(choices=[('PENDING', 'Pendiente'), ('PROCESSING', 'Procesando'), ('PROCESSED', 'Procesado'), ('ERROR', 'Error')], default='PENDING', max_length=10, verbose_name='estado')),
                ('ai_error', models.TextField(blank=True, verbose_name='error de la IA')),
                ('record_status', models.CharField(choices=[('ACTIVE', 'Activo'), ('INACTIVE', 'Inactivo')], default='ACTIVE', max_length=8, verbose_name='estado del registro')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='creado')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='actualizado')),
                ('material', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='lessons', to='materials.originalmaterial', verbose_name='páginas del libro')),
                ('subject', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='lessons', to='materials.subject', verbose_name='materia')),
                ('teacher', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='lessons', to=settings.AUTH_USER_MODEL, verbose_name='docente')),
            ],
            options={
                'verbose_name': 'clase planificada',
                'verbose_name_plural': 'clases planificadas',
                'db_table': 'trx_lesson_plan',
                'ordering': ['-created_at'],
            },
        ),
        migrations.CreateModel(
            name='LessonAdaptation',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('condition', models.CharField(choices=[('DYSLEXIA', 'DEA: Dislexia'), ('DYSCALCULIA', 'DEA: Discalculia'), ('ADHD', 'TDAH'), ('ASD', 'Trastorno del Espectro Autista (TEA)'), ('ID_MILD', 'Discapacidad intelectual leve'), ('ID_MODERATE', 'Discapacidad intelectual moderada')], max_length=20, verbose_name='condición')),
                ('grade', models.CharField(choices=[('ACCESS', 'Grado 1 · De acceso'), ('NON_SIGNIFICANT', 'Grado 2 · No significativa'), ('SIGNIFICANT', 'Grado 3 · Significativa')], max_length=16, verbose_name='grado de adaptación')),
                ('suggested_grade', models.CharField(blank=True, choices=[('ACCESS', 'Grado 1 · De acceso'), ('NON_SIGNIFICANT', 'Grado 2 · No significativa'), ('SIGNIFICANT', 'Grado 3 · Significativa')], max_length=16, verbose_name='grado sugerido por la IA')),
                ('content', models.JSONField(verbose_name='contenido')),
                ('ai_model', models.CharField(blank=True, max_length=50, verbose_name='modelo de IA')),
                ('record_status', models.CharField(choices=[('ACTIVE', 'Activo'), ('INACTIVE', 'Inactivo')], default='ACTIVE', max_length=8, verbose_name='estado del registro')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='creado')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='actualizado')),
                ('student', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='lesson_adaptations', to='students.student', verbose_name='estudiante')),
                ('worksheet', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='lesson_adaptations', to='adaptations.curricularadaptation', verbose_name='ficha adaptada')),
                ('lesson', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='adaptations', to='adaptations.lessonplan', verbose_name='clase')),
            ],
            options={
                'verbose_name': 'clase adaptada',
                'verbose_name_plural': 'clases adaptadas',
                'db_table': 'trx_lesson_adaptation',
                'ordering': ['student__created_at'],
            },
        ),
        migrations.AddConstraint(
            model_name='lessonplan',
            constraint=models.CheckConstraint(condition=models.Q(('status__in', ['PENDING', 'PROCESSING', 'PROCESSED', 'ERROR'])), name='lesson_status_valid'),
        ),
        migrations.AddConstraint(
            model_name='lessonplan',
            constraint=models.CheckConstraint(condition=models.Q(('record_status__in', ['ACTIVE', 'INACTIVE'])), name='lesson_record_status_valid'),
        ),
        migrations.AddConstraint(
            model_name='lessonadaptation',
            constraint=models.UniqueConstraint(fields=('lesson', 'student'), name='lesson_adaptation_unique'),
        ),
        migrations.AddConstraint(
            model_name='lessonadaptation',
            constraint=models.CheckConstraint(condition=models.Q(('condition__in', ['DYSLEXIA', 'DYSCALCULIA', 'ADHD', 'ASD', 'ID_MILD', 'ID_MODERATE'])), name='lesson_adaptation_condition_valid'),
        ),
        migrations.AddConstraint(
            model_name='lessonadaptation',
            constraint=models.CheckConstraint(condition=models.Q(('grade__in', ['ACCESS', 'NON_SIGNIFICANT', 'SIGNIFICANT'])), name='lesson_adaptation_grade_valid'),
        ),
        migrations.AddConstraint(
            model_name='lessonadaptation',
            constraint=models.CheckConstraint(condition=models.Q(('record_status__in', ['ACTIVE', 'INACTIVE'])), name='lesson_adaptation_record_status_valid'),
        ),
    ]
