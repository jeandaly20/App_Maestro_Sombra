from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('students', '0006_diagnosis_document'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.RemoveConstraint(
            model_name='student',
            name='student_diagnosis_has_date',
        ),
        migrations.RemoveField(
            model_name='student',
            name='diagnosis_reference',
        ),
        migrations.AddField(
            model_name='student',
            name='diagnosis_check',
            field=models.JSONField(blank=True, editable=False, null=True, verbose_name='revisión automática del documento'),
        ),
        migrations.AddConstraint(
            model_name='student',
            constraint=models.CheckConstraint(condition=models.Q(('diagnosis_source', 'IN_EVALUATION'), ('diagnosis_date__isnull', False), models.Q(('diagnosis_file', ''), _negated=True), _connector='OR'), name='student_diagnosis_has_date'),
        ),
    ]
