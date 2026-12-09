import django.contrib.postgres.fields
from django.db import migrations, models


def fill_conditions(apps, schema_editor):
    for name in ('CurricularAdaptation', 'LessonAdaptation'):
        model = apps.get_model('adaptations', name)
        model.objects.filter(conditions=[]).update(conditions=ArrayFieldValue())


class ArrayFieldValue(models.Func):
    template = 'ARRAY[%(expressions)s]::varchar(20)[]'

    def __init__(self):
        super().__init__(models.F('condition'))


class Migration(migrations.Migration):
    dependencies = [
        ('adaptations', '0003_lesson_plan'),
        ('materials', '0003_originalmaterial_record_status_subject_record_status_and_more'),
        ('students', '0007_document_check'),
    ]

    operations = [
        migrations.AddField(
            model_name='curricularadaptation',
            name='conditions',
            field=django.contrib.postgres.fields.ArrayField(base_field=models.CharField(choices=[('DYSLEXIA', 'DEA: Dislexia'), ('DYSCALCULIA', 'DEA: Discalculia'), ('ADHD', 'TDAH'), ('ASD', 'Trastorno del Espectro Autista (TEA)'), ('ID_MILD', 'Discapacidad intelectual leve'), ('ID_MODERATE', 'Discapacidad intelectual moderada')], max_length=20), default=list, size=None, verbose_name='condiciones adaptadas'),
        ),
        migrations.AddField(
            model_name='lessonadaptation',
            name='conditions',
            field=django.contrib.postgres.fields.ArrayField(base_field=models.CharField(choices=[('DYSLEXIA', 'DEA: Dislexia'), ('DYSCALCULIA', 'DEA: Discalculia'), ('ADHD', 'TDAH'), ('ASD', 'Trastorno del Espectro Autista (TEA)'), ('ID_MILD', 'Discapacidad intelectual leve'), ('ID_MODERATE', 'Discapacidad intelectual moderada')], max_length=20), default=list, size=None, verbose_name='condiciones adaptadas'),
        ),
        migrations.RunPython(fill_conditions, migrations.RunPython.noop),
        migrations.AddConstraint(
            model_name='curricularadaptation',
            constraint=models.CheckConstraint(condition=models.Q(('conditions__contained_by', ['DYSLEXIA', 'DYSCALCULIA', 'ADHD', 'ASD', 'ID_MILD', 'ID_MODERATE']), ('conditions__len__gte', 1)), name='adaptation_conditions_valid'),
        ),
        migrations.AddConstraint(
            model_name='lessonadaptation',
            constraint=models.CheckConstraint(condition=models.Q(('conditions__contained_by', ['DYSLEXIA', 'DYSCALCULIA', 'ADHD', 'ASD', 'ID_MILD', 'ID_MODERATE']), ('conditions__len__gte', 1)), name='lesson_adaptation_conditions_valid'),
        ),
    ]
