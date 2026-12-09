from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('materials', '0004_inactive_material_without_file'),
    ]

    operations = [
        migrations.AddField(
            model_name='originalmaterial',
            name='job',
            field=models.JSONField(blank=True, null=True, verbose_name='pedido de adaptación'),
        ),
        migrations.AddField(
            model_name='originalmaterial',
            name='progress',
            field=models.CharField(blank=True, max_length=120, verbose_name='avance'),
        ),
    ]
