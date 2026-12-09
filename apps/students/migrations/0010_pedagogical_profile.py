import apps.core.fields
from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ('students', '0009_msp_certificate_label'),
    ]

    operations = [
        migrations.AddField(
            model_name='student',
            name='learning_barriers',
            field=apps.core.fields.EncryptedTextField(blank=True, default='', verbose_name='barreras de aprendizaje observadas'),
        ),
        migrations.AddField(
            model_name='student',
            name='learning_strengths',
            field=apps.core.fields.EncryptedTextField(blank=True, default='', verbose_name='fortalezas del estudiante'),
        ),
        migrations.AddField(
            model_name='student',
            name='pedagogical_supports',
            field=apps.core.fields.EncryptedTextField(blank=True, default='', verbose_name='apoyos pedagógicos individuales'),
        ),
    ]
