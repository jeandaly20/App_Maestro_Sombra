from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('students', '0013_evaluation_treatment'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.RemoveConstraint(
            model_name='student',
            name='student_diagnosis_has_date',
        ),
        migrations.AddConstraint(
            model_name='student',
            constraint=models.CheckConstraint(condition=models.Q(('diagnosis_source', 'IN_EVALUATION'), ('diagnosis_date__isnull', False), models.Q(('diagnosis_file', ''), _negated=True), ('record_status', 'INACTIVE'), _connector='OR'), name='student_diagnosis_has_date'),
        ),
    ]
