from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('adaptations', '0005_lesson_adaptation_status'),
    ]

    operations = [
        migrations.AddField(
            model_name='lessonplan',
            name='progress',
            field=models.CharField(blank=True, max_length=120, verbose_name='avance'),
        ),
    ]
