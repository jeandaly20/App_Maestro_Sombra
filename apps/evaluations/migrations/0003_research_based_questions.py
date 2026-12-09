from django.db import migrations, models


ACCURACY_TO_ACHIEVEMENT = {'BELOW_50': 'NOT_YET', 'BETWEEN_50_75': 'NEAR', 'ABOVE_75': 'ACHIEVES'}


def carry_over_accuracy(apps, schema_editor):
    evaluation = apps.get_model('evaluations', 'Evaluation')
    for old, new in ACCURACY_TO_ACHIEVEMENT.items():
        evaluation.objects.filter(accuracy_range=old).update(achievement_level=new)


class Migration(migrations.Migration):
    dependencies = [
        ('adaptations', '0005_lesson_adaptation_status'),
        ('evaluations', '0002_evaluation_record_status_and_more'),
    ]

    operations = [
        migrations.RemoveConstraint(
            model_name='evaluation',
            name='evaluation_autonomy_valid',
        ),
        migrations.RemoveConstraint(
            model_name='evaluation',
            name='evaluation_accuracy_valid',
        ),
        migrations.AddField(
            model_name='evaluation',
            name='achievement_level',
            field=models.CharField(blank=True, choices=[('MASTERS', 'Domina los aprendizajes (9 a 10)'), ('ACHIEVES', 'Alcanza los aprendizajes (7 a 8)'), ('NEAR', 'Está próximo a alcanzar (4 a 6)'), ('NOT_YET', 'No alcanza los aprendizajes (4 o menos)')], max_length=8, verbose_name='nivel de logro'),
        ),
        migrations.RunPython(carry_over_accuracy, migrations.RunPython.noop),
        migrations.RemoveField(
            model_name='evaluation',
            name='accuracy_range',
        ),
        migrations.AddField(
            model_name='evaluation',
            name='goal_attainment',
            field=models.CharField(blank=True, choices=[('MUCH_LESS', 'Mucho menos de lo esperado (−2)'), ('LESS', 'Menos de lo esperado (−1)'), ('EXPECTED', 'Lo esperado (0)'), ('MORE', 'Más de lo esperado (+1)'), ('MUCH_MORE', 'Mucho más de lo esperado (+2)')], max_length=10, verbose_name='logro del objetivo adaptado'),
        ),
        migrations.AlterField(
            model_name='evaluation',
            name='autonomy_level',
            field=models.CharField(blank=True, choices=[('AUTONOMOUS', 'Sin apoyo (autónomo)'), ('OCCASIONAL_SUPPORT', 'Apoyo puntual'), ('FREQUENT_SUPPORT', 'Apoyo frecuente'), ('CONSTANT_SUPPORT', 'Apoyo constante')], max_length=18, verbose_name='nivel de apoyo'),
        ),
        migrations.AddConstraint(
            model_name='evaluation',
            constraint=models.CheckConstraint(condition=models.Q(('autonomy_level', ''), ('autonomy_level__in', ['AUTONOMOUS', 'OCCASIONAL_SUPPORT', 'FREQUENT_SUPPORT', 'CONSTANT_SUPPORT']), _connector='OR'), name='evaluation_autonomy_valid'),
        ),
        migrations.AddConstraint(
            model_name='evaluation',
            constraint=models.CheckConstraint(condition=models.Q(('goal_attainment', ''), ('goal_attainment__in', ['MUCH_LESS', 'LESS', 'EXPECTED', 'MORE', 'MUCH_MORE']), _connector='OR'), name='evaluation_goal_valid'),
        ),
        migrations.AddConstraint(
            model_name='evaluation',
            constraint=models.CheckConstraint(condition=models.Q(('achievement_level', ''), ('achievement_level__in', ['MASTERS', 'ACHIEVES', 'NEAR', 'NOT_YET']), _connector='OR'), name='evaluation_achievement_valid'),
        ),
    ]
