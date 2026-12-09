import apps.core.fields
import django.db.models.deletion
import uuid
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ('adaptations', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='Evaluation',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('autonomy_level', models.CharField(blank=True, choices=[('AUTONOMOUS', 'Totalmente autónomo'), ('OCCASIONAL_SUPPORT', 'Con apoyo puntual'), ('CONSTANT_SUPPORT', 'Apoyo constante')], max_length=18, verbose_name='nivel de autonomía')),
                ('comprehension', models.CharField(blank=True, choices=[('YES', 'Sí, con facilidad'), ('DIFFICULTY', 'Dificultad en palabras o símbolos'), ('NO', 'No comprendió')], max_length=10, verbose_name='comprensión')),
                ('overload', models.CharField(blank=True, choices=[('NONE', 'No'), ('MILD', 'Leve'), ('EVIDENT', 'Evidente')], max_length=8, verbose_name='sobrecarga')),
                ('accuracy_range', models.CharField(blank=True, choices=[('BELOW_50', 'Menos del 50 %'), ('BETWEEN_50_75', 'Entre 50 % y 75 %'), ('ABOVE_75', 'Más del 75 %')], max_length=13, verbose_name='rango de acierto')),
                ('observation', apps.core.fields.EncryptedTextField(blank=True, help_text='Se guarda cifrada.', verbose_name='observación')),
                ('regeneration_requested', models.BooleanField(default=False, verbose_name='solicita regeneración')),
                ('status', models.CharField(choices=[('DRAFT', 'Borrador'), ('FINAL', 'Finalizada')], default='DRAFT', max_length=5, verbose_name='estado')),
                ('ai_recommendation', models.TextField(blank=True, verbose_name='recomendación de la IA')),
                ('recommended_at', models.DateTimeField(blank=True, null=True, verbose_name='fecha de la recomendación')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='creado')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='actualizado')),
                ('adaptation', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='evaluation', to='adaptations.curricularadaptation', verbose_name='adaptación')),
            ],
            options={
                'verbose_name': 'evaluación',
                'verbose_name_plural': 'evaluaciones',
                'ordering': ['-updated_at'],
            },
        ),
        migrations.AddConstraint(
            model_name='evaluation',
            constraint=models.CheckConstraint(condition=models.Q(('status__in', ['DRAFT', 'FINAL'])), name='evaluation_status_valid'),
        ),
        migrations.AddConstraint(
            model_name='evaluation',
            constraint=models.CheckConstraint(condition=models.Q(('autonomy_level', ''), ('autonomy_level__in', ['AUTONOMOUS', 'OCCASIONAL_SUPPORT', 'CONSTANT_SUPPORT']), _connector='OR'), name='evaluation_autonomy_valid'),
        ),
        migrations.AddConstraint(
            model_name='evaluation',
            constraint=models.CheckConstraint(condition=models.Q(('comprehension', ''), ('comprehension__in', ['YES', 'DIFFICULTY', 'NO']), _connector='OR'), name='evaluation_comprehension_valid'),
        ),
        migrations.AddConstraint(
            model_name='evaluation',
            constraint=models.CheckConstraint(condition=models.Q(('overload', ''), ('overload__in', ['NONE', 'MILD', 'EVIDENT']), _connector='OR'), name='evaluation_overload_valid'),
        ),
        migrations.AddConstraint(
            model_name='evaluation',
            constraint=models.CheckConstraint(condition=models.Q(('accuracy_range', ''), ('accuracy_range__in', ['BELOW_50', 'BETWEEN_50_75', 'ABOVE_75']), _connector='OR'), name='evaluation_accuracy_valid'),
        ),
        migrations.AddConstraint(
            model_name='evaluation',
            constraint=models.CheckConstraint(condition=models.Q(('status', 'DRAFT'), models.Q(models.Q(('autonomy_level', ''), _negated=True), models.Q(('comprehension', ''), _negated=True)), _connector='OR'), name='evaluation_final_is_complete'),
        ),
        migrations.AddConstraint(
            model_name='evaluation',
            constraint=models.CheckConstraint(condition=models.Q(('ai_recommendation', ''), ('recommended_at__isnull', False), _connector='OR'), name='evaluation_recommendation_has_date'),
        ),
    ]
