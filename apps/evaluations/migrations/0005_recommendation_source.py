from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('evaluations', '0004_applied_supports_and_reviews'),
    ]

    operations = [
        migrations.AddField(
            model_name='evaluation',
            name='local_recommendations',
            field=models.JSONField(blank=True, default=list, verbose_name='recomendaciones locales'),
        ),
        migrations.AddField(
            model_name='evaluation',
            name='recommendation_note',
            field=models.CharField(blank=True, max_length=200, verbose_name='motivo del origen'),
        ),
        migrations.AddField(
            model_name='evaluation',
            name='recommendation_reviewed_at',
            field=models.DateTimeField(blank=True, null=True, verbose_name='recomendación revisada por el docente'),
        ),
        migrations.AddField(
            model_name='evaluation',
            name='recommendation_source',
            field=models.CharField(blank=True, choices=[('AI', 'Generada por IA'), ('LOCAL', 'Generada con reglas locales')], max_length=5, verbose_name='origen de la recomendación'),
        ),
    ]
