import apps.core.fields
import django.contrib.postgres.fields
import django.db.models.deletion
import uuid
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Student',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('pseudonym', models.CharField(editable=False, max_length=20, unique=True, verbose_name='seudónimo')),
                ('name', apps.core.fields.EncryptedTextField(help_text='Se guarda cifrado.', verbose_name='nombre')),
                ('birth_date', models.DateField(verbose_name='fecha de nacimiento')),
                ('grade', models.CharField(choices=[('EGB_1', '1.º de EGB'), ('EGB_2', '2.º de EGB'), ('EGB_3', '3.º de EGB'), ('EGB_4', '4.º de EGB'), ('EGB_5', '5.º de EGB'), ('EGB_6', '6.º de EGB'), ('EGB_7', '7.º de EGB'), ('EGB_8', '8.º de EGB'), ('EGB_9', '9.º de EGB'), ('EGB_10', '10.º de EGB')], max_length=10, verbose_name='grado')),
                ('conditions', django.contrib.postgres.fields.ArrayField(base_field=models.CharField(choices=[('DYSLEXIA', 'DEA: Dislexia'), ('DYSCALCULIA', 'DEA: Discalculia'), ('ADHD', 'TDAH'), ('ASD', 'Trastorno del Espectro Autista (TEA)'), ('ID_MILD', 'Discapacidad intelectual leve'), ('ID_MODERATE', 'Discapacidad intelectual moderada')], max_length=20), help_text='Una o varias condiciones (p. ej. dislexia y discalculia).', size=None, verbose_name='condiciones NEE')),
                ('notes', apps.core.fields.EncryptedTextField(blank=True, help_text='Se guardan cifradas.', verbose_name='observaciones')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='creado')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='actualizado')),
                ('teacher', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='students', to=settings.AUTH_USER_MODEL, verbose_name='docente')),
            ],
            options={
                'verbose_name': 'estudiante',
                'verbose_name_plural': 'estudiantes',
                'ordering': ['grade', 'pseudonym'],
            },
        ),
        migrations.AddConstraint(
            model_name='student',
            constraint=models.CheckConstraint(condition=models.Q(('conditions__contained_by', ['DYSLEXIA', 'DYSCALCULIA', 'ADHD', 'ASD', 'ID_MILD', 'ID_MODERATE'])), name='student_conditions_valid'),
        ),
        migrations.AddConstraint(
            model_name='student',
            constraint=models.CheckConstraint(condition=models.Q(('conditions__len__gte', 1)), name='student_has_condition'),
        ),
        migrations.AddConstraint(
            model_name='student',
            constraint=models.CheckConstraint(condition=models.Q(('grade__in', ['EGB_1', 'EGB_2', 'EGB_3', 'EGB_4', 'EGB_5', 'EGB_6', 'EGB_7', 'EGB_8', 'EGB_9', 'EGB_10'])), name='student_grade_valid'),
        ),
    ]
