import os

from django.core.exceptions import ImproperlyConfigured

from .settings import *  # noqa: F401,F403
from .settings import BASE_DIR, DATABASES

TEST_DB_NAME = os.getenv('TEST_DB_NAME', '')
if not TEST_DB_NAME or TEST_DB_NAME == DATABASES['default']['NAME']:
    raise ImproperlyConfigured('Configura TEST_DB_NAME con la base exclusiva de pruebas (distinta de la base de la '
                               'aplicación) antes de usar config.settings_test.')

DATABASES = {
    'default': {
        **DATABASES['default'],
        'NAME': TEST_DB_NAME,
        'USER': os.getenv('TEST_DB_USER', ''),
        'PASSWORD': os.getenv('TEST_DB_PASSWORD', ''),
        'CONN_MAX_AGE': 0,
        'TEST': {'NAME': TEST_DB_NAME},
    }
}
if not DATABASES['default']['USER'] or DATABASES['default']['USER'] == os.getenv('DB_USER', 'maestro_app'):
    raise ImproperlyConfigured('Configura TEST_DB_USER con el usuario exclusivo de pruebas (no el de la aplicación).')


# ------------------------------------------------------------------------------
AI_PARALLEL_STUDENTS = 1
MEDIA_ROOT = BASE_DIR / 'media_pruebas'
FIELD_ENCRYPTION_KEY = os.getenv('TEST_FIELD_ENCRYPTION_KEY', FIELD_ENCRYPTION_KEY)  # noqa: F405
