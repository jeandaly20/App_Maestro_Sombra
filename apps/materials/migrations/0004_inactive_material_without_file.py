from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('materials', '0003_originalmaterial_record_status_subject_record_status_and_more'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.RemoveConstraint(
            model_name='originalmaterial',
            name='material_content_matches_type',
        ),
        migrations.AddConstraint(
            model_name='originalmaterial',
            constraint=models.CheckConstraint(condition=models.Q(models.Q(('input_type', 'TEXT'), models.Q(('input_text', ''), _negated=True)), models.Q(models.Q(('input_type', 'TEXT'), _negated=True), models.Q(('file', ''), _negated=True)), ('record_status', 'INACTIVE'), _connector='OR'), name='material_content_matches_type'),
        ),
    ]
