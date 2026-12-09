import apps.accounts.models
import django.db.models.functions.text
import django.utils.timezone
import uuid
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ('auth', '0012_alter_user_first_name_max_length'),
    ]

    operations = [
        migrations.CreateModel(
            name='Teacher',
            fields=[
                ('password', models.CharField(max_length=128, verbose_name='password')),
                ('last_login', models.DateTimeField(blank=True, null=True, verbose_name='last login')),
                ('is_superuser', models.BooleanField(default=False, help_text='Designates that this user has all permissions without explicitly assigning them.', verbose_name='superuser status')),
                ('is_staff', models.BooleanField(default=False, help_text='Designates whether the user can log into this admin site.', verbose_name='staff status')),
                ('is_active', models.BooleanField(default=True, help_text='Designates whether this user should be treated as active. Unselect this instead of deleting accounts.', verbose_name='active')),
                ('date_joined', models.DateTimeField(default=django.utils.timezone.now, verbose_name='date joined')),
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('full_name', models.CharField(max_length=150, verbose_name='nombre completo')),
                ('email', models.EmailField(max_length=254, unique=True, verbose_name='correo electrónico')),
                ('specialty', models.CharField(blank=True, choices=[('SPECIAL_EDUCATION', 'Educación especial / inclusiva'), ('SHADOW_TEACHER', 'Acompañamiento pedagógico / maestro sombra'), ('PSYCHOPEDAGOGY', 'Psicopedagogía y orientación (DECE/UDAI)'), ('EARLY_EDUCATION', 'Educación inicial'), ('BASIC_EDUCATION', 'Educación General Básica'), ('HIGH_SCHOOL', 'Bachillerato')], max_length=20, verbose_name='especialidad')),
                ('accepted_terms', models.BooleanField(default=False, verbose_name='aceptó los términos')),
                ('terms_accepted_at', models.DateTimeField(blank=True, null=True, verbose_name='fecha de aceptación de términos')),
                ('groups', models.ManyToManyField(blank=True, help_text='The groups this user belongs to. A user will get all permissions granted to each of their groups.', related_name='user_set', related_query_name='user', to='auth.group', verbose_name='groups')),
                ('user_permissions', models.ManyToManyField(blank=True, help_text='Specific permissions for this user.', related_name='user_set', related_query_name='user', to='auth.permission', verbose_name='user permissions')),
            ],
            options={
                'verbose_name': 'docente',
                'verbose_name_plural': 'docentes',
                'ordering': ['full_name'],
            },
            managers=[
                ('objects', apps.accounts.models.TeacherManager()),
            ],
        ),
        migrations.AddConstraint(
            model_name='teacher',
            constraint=models.CheckConstraint(condition=models.Q(('email', django.db.models.functions.text.Lower('email'))), name='teacher_email_lowercase'),
        ),
        migrations.AddConstraint(
            model_name='teacher',
            constraint=models.CheckConstraint(condition=models.Q(('specialty', ''), ('specialty__in', ['SPECIAL_EDUCATION', 'SHADOW_TEACHER', 'PSYCHOPEDAGOGY', 'EARLY_EDUCATION', 'BASIC_EDUCATION', 'HIGH_SCHOOL']), _connector='OR'), name='teacher_specialty_valid'),
        ),
        migrations.AddConstraint(
            model_name='teacher',
            constraint=models.CheckConstraint(condition=models.Q(('accepted_terms', False), ('terms_accepted_at__isnull', False), _connector='OR'), name='teacher_terms_have_date'),
        ),
    ]
