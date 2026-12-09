import apps.core.fields
import django.contrib.postgres.fields
import django.db.models.deletion
import uuid
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('adaptations', '0006_progress_and_job'),
        ('evaluations', '0003_research_based_questions'),
        ('students', '0012_existing_consents'),
    ]

    operations = [
        migrations.CreateModel(
            name='RecommendationReview',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('key', models.CharField(max_length=120, verbose_name='recomendación')),
                ('evidence', models.CharField(max_length=64, verbose_name='huella de la evidencia')),
                ('decision', models.CharField(choices=[('CONSIDERED', 'La tendré en cuenta'), ('DISMISSED', 'No aplica por ahora')], max_length=10, verbose_name='decisión')),
                ('decided_at', models.DateTimeField(auto_now=True, verbose_name='fecha de la revisión')),
            ],
            options={
                'verbose_name': 'revisión de recomendación',
                'verbose_name_plural': 'revisiones de recomendaciones',
                'db_table': 'trx_recommendation_review',
            },
        ),
        migrations.AddField(
            model_name='evaluation',
            name='supports_applied',
            field=django.contrib.postgres.fields.ArrayField(base_field=models.CharField(choices=[('instrucciones_breves', 'Instrucciones breves o segmentadas'), ('lectura_acompanada', 'Lectura acompañada'), ('apoyos_visuales', 'Apoyos visuales'), ('pausas', 'Pausas programadas'), ('material_concreto', 'Material concreto'), ('tiempo_extra', 'Tiempo adicional'), ('ubicacion', 'Ubicación en el aula'), ('anticipacion', 'Anticipación de la rutina'), ('refuerzo', 'Refuerzo positivo'), ('tecnologia', 'Apoyo tecnológico')], max_length=24), blank=True, default=list, size=None, verbose_name='apoyos aplicados durante la actividad'),
        ),
        migrations.AddField(
            model_name='evaluation',
            name='supports_note',
            field=apps.core.fields.EncryptedTextField(blank=True, help_text='Se guarda cifrada.', verbose_name='descripción de los apoyos aplicados'),
        ),
        migrations.AddField(
            model_name='evaluation',
            name='supports_useful',
            field=django.contrib.postgres.fields.ArrayField(base_field=models.CharField(choices=[('instrucciones_breves', 'Instrucciones breves o segmentadas'), ('lectura_acompanada', 'Lectura acompañada'), ('apoyos_visuales', 'Apoyos visuales'), ('pausas', 'Pausas programadas'), ('material_concreto', 'Material concreto'), ('tiempo_extra', 'Tiempo adicional'), ('ubicacion', 'Ubicación en el aula'), ('anticipacion', 'Anticipación de la rutina'), ('refuerzo', 'Refuerzo positivo'), ('tecnologia', 'Apoyo tecnológico')], max_length=24), blank=True, default=list, size=None, verbose_name='apoyos que el docente considera útiles'),
        ),
        migrations.AddConstraint(
            model_name='evaluation',
            constraint=models.CheckConstraint(condition=models.Q(('supports_applied__contained_by', ['instrucciones_breves', 'lectura_acompanada', 'apoyos_visuales', 'pausas', 'material_concreto', 'tiempo_extra', 'ubicacion', 'anticipacion', 'refuerzo', 'tecnologia'])), name='evaluation_supports_applied_valid'),
        ),
        migrations.AddConstraint(
            model_name='evaluation',
            constraint=models.CheckConstraint(condition=models.Q(('supports_useful__contained_by', models.F('supports_applied'))), name='evaluation_supports_useful_were_applied'),
        ),
        migrations.AddField(
            model_name='recommendationreview',
            name='student',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='recommendation_reviews', to='students.student', verbose_name='estudiante'),
        ),
        migrations.AddConstraint(
            model_name='recommendationreview',
            constraint=models.UniqueConstraint(fields=('student', 'key'), name='recommendation_review_unique'),
        ),
        migrations.AddConstraint(
            model_name='recommendationreview',
            constraint=models.CheckConstraint(condition=models.Q(('decision__in', ['CONSIDERED', 'DISMISSED'])), name='recommendation_review_decision_valid'),
        ),
    ]
