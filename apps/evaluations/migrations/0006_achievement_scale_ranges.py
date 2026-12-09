from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('evaluations', '0005_recommendation_source'),
    ]

    operations = [
        migrations.AlterField(
            model_name='evaluation',
            name='achievement_level',
            field=models.CharField(blank=True, choices=[('MASTERS', 'Domina los aprendizajes (9,00 a 10,00)'), ('ACHIEVES', 'Alcanza los aprendizajes (7,00 a 8,99)'), ('NEAR', 'Está próximo a alcanzar (4,01 a 6,99)'), ('NOT_YET', 'No alcanza los aprendizajes (4,00 o menos)')], max_length=8, verbose_name='nivel de logro'),
        ),
    ]
