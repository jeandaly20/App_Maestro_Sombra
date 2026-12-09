import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent


# ------------------------------------------------------------------------------
load_dotenv(BASE_DIR / '.env', override=True)

SECRET_KEY = os.environ['DJANGO_SECRET_KEY']

DEBUG = os.getenv('DJANGO_DEBUG', 'False') == 'True'

ALLOWED_HOSTS = os.getenv('DJANGO_ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')


# ------------------------------------------------------------------------------
FIELD_ENCRYPTION_KEY = os.environ['FIELD_ENCRYPTION_KEY']

GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
GEMINI_MODEL = os.getenv('GEMINI_MODEL', 'gemini-flash-lite-latest')
GEMINI_FALLBACK_MODELS = [name.strip() for name in os.getenv(
    'GEMINI_FALLBACK_MODELS', 'gemini-3.1-flash-lite,gemini-3-flash-preview').split(',') if name.strip()]


# ------------------------------------------------------------------------------
GEMINI_TIMEOUT_SECONDS = int(os.getenv('GEMINI_TIMEOUT_SECONDS', '30'))
GEMINI_TIMEOUT_PER_IMAGE_SECONDS = 5
GEMINI_MAX_TIMEOUT_SECONDS = 60
AI_PARALLEL_STUDENTS = int(os.getenv('AI_PARALLEL_STUDENTS', '3'))
AI_PROFILE_TRANSFER_ENABLED = os.getenv('AI_PROFILE_TRANSFER_ENABLED', 'False') == 'True'
AI_EVALUATION_TRANSFER_ENABLED = os.getenv('AI_EVALUATION_TRANSFER_ENABLED', 'False') == 'True'


# ------------------------------------------------------------------------------
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.postgres',
    'apps.core',
    'apps.accounts',
    'apps.students',
    'apps.materials',
    'apps.adaptations',
    'apps.evaluations',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'apps.core.middleware.AdminPanelOnlyMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'apps.core.context_processors.pending_download',
            ],
            'builtins': ['apps.core.templatetags.assets'],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'


# ------------------------------------------------------------------------------
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.getenv('DB_NAME', 'maestro_sombra_app'),
        'USER': os.getenv('DB_USER', 'maestro_app'),
        'PASSWORD': os.getenv('DB_PASSWORD', ''),
        'HOST': os.getenv('DB_HOST', 'localhost'),
        'PORT': os.getenv('DB_PORT', '5432'),
        'CONN_MAX_AGE': 60,
    }
}


# ------------------------------------------------------------------------------
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.db.DatabaseCache',
        'LOCATION': 'cache_maestro_sombra',
    }
}


# ------------------------------------------------------------------------------
AUTH_USER_MODEL = 'accounts.Teacher'
LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'home'
LOGOUT_REDIRECT_URL = 'login'

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'OPTIONS': {'min_length': 8},
    },
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]


# ------------------------------------------------------------------------------
SESSION_COOKIE_AGE = 60 * 60 * 8
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Lax'
CSRF_COOKIE_HTTPONLY = True


# ------------------------------------------------------------------------------
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
SECURE_SSL_REDIRECT = not DEBUG
SECURE_HSTS_SECONDS = 0 if DEBUG else 60 * 60 * 24 * 30


# ------------------------------------------------------------------------------
X_FRAME_OPTIONS = 'DENY'
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = 'same-origin'


# ------------------------------------------------------------------------------
EMAIL_BACKEND = os.getenv('EMAIL_BACKEND', 'django.core.mail.backends.console.EmailBackend')
EMAIL_HOST = os.getenv('EMAIL_HOST', '')
EMAIL_PORT = int(os.getenv('EMAIL_PORT', '587'))
EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD', '')
EMAIL_USE_TLS = True
EMAIL_TIMEOUT = 15
DEFAULT_FROM_EMAIL = os.getenv('DEFAULT_FROM_EMAIL', 'Maestro Sombra <no-responder@maestrosombra.local>')
PASSWORD_RESET_TIMEOUT = 60 * 60


# ------------------------------------------------------------------------------
MAX_UPLOAD_MB = 10
DATA_UPLOAD_MAX_MEMORY_SIZE = MAX_UPLOAD_MB * 1024 * 1024
FILE_UPLOAD_MAX_MEMORY_SIZE = 2 * 1024 * 1024
FILE_UPLOAD_PERMISSIONS = 0o640


# ------------------------------------------------------------------------------
DIAGNOSIS_DOCUMENT_REQUIRED = os.getenv('DIAGNOSIS_DOCUMENT_REQUIRED', 'False').lower() in ('1', 'true', 'yes')


# ------------------------------------------------------------------------------
TESSERACT_CMD = os.getenv('TESSERACT_CMD', '')
TESSERACT_DATA_DIR = os.getenv('TESSERACT_DATA_DIR', '')


# ------------------------------------------------------------------------------
MANUAL_ADAPTATION_MINUTES = int(os.getenv('MANUAL_ADAPTATION_MINUTES', '60'))


# ------------------------------------------------------------------------------
LANGUAGE_CODE = 'es'
LANGUAGES = [('es', 'Español')]
TIME_ZONE = os.getenv('TIME_ZONE', 'America/Guayaquil')
USE_I18N = True
USE_TZ = True


# ------------------------------------------------------------------------------
STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# ------------------------------------------------------------------------------
BACKUP_DIR = Path(os.getenv('BACKUP_DIR', BASE_DIR / 'respaldos'))
BACKUP_KEEP = int(os.getenv('BACKUP_KEEP', '14'))
PG_BIN_DIR = os.getenv('PG_BIN_DIR', '')


# ------------------------------------------------------------------------------
LOGS_DIR = BASE_DIR / 'logs'
LOGS_DIR.mkdir(exist_ok=True)

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'iso': {
            'format': '{asctime} {levelname} {name} {message}',
            'style': '{',
            'datefmt': '%Y-%m-%dT%H:%M:%S%z',
        },
    },
    'handlers': {
        'console': {'class': 'logging.StreamHandler', 'formatter': 'iso'},
        'file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': LOGS_DIR / 'maestro_sombra.log',
            'maxBytes': 5 * 1024 * 1024,
            'backupCount': 5,
            'encoding': 'utf-8',
            'formatter': 'iso',
        },
    },
    'loggers': {
        'django.security': {'handlers': ['console', 'file'], 'level': 'WARNING'},
        'maestro_sombra': {'handlers': ['console', 'file'], 'level': 'INFO'},
    },
}
