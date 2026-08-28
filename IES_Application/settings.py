"""
Django settings for IES_Application project.
"""

from pathlib import Path
from decouple import config

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent


# SECURITY WARNING: keep the secret key used in production secret!
# Now read from a .env file instead of hardcoded in source control.
SECRET_KEY = config("SECRET_KEY")

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = config("DEBUG", default=True, cast=bool)

ALLOWED_HOSTS = config("ALLOWED_HOSTS", default="localhost,127.0.0.1").split(",")


# Application definition

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Third-party
    'rest_framework',
    'rest_framework_simplejwt',
    'corsheaders',

    # IES apps
    'accounts',
    'dc',
    'co',
    'ar',
    'bi',
    'reports',
    'ed',
]

# Use our custom User model (IES_USERS) instead of Django's default
AUTH_USER_MODEL = "accounts.User"


MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'IES_Application.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'IES_Application.wsgi.application'


# Database
# https://docs.djangoproject.com/en/6.0/ref/settings/#databases
# Credentials now read from .env instead of hardcoded here.

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': config("DB_NAME", default="IES_DB"),
        'USER': config("DB_USER", default="root"),
        'PASSWORD': config("DB_PASSWORD"),
        'HOST': config("DB_HOST", default="localhost"),
        'PORT': config("DB_PORT", default="3306"),
    }
}


# Password validation
# https://docs.djangoproject.com/en/6.0/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Django REST Framework configuration
# This is what makes DRF authenticate requests using JWT (Authorization: Bearer <token>)
# instead of Django's default session/cookie auth.

# ---------------------------------------------------------------------------
# CORS — allows the React dev server (different port = different origin)
# to call this API from the browser. Without this, the browser blocks
# every request before it even reaches Django, and preflight OPTIONS
# requests get evaluated against view permissions incorrectly.
# ---------------------------------------------------------------------------
CORS_ALLOWED_ORIGINS = config(
    "CORS_ALLOWED_ORIGINS", default="http://localhost:5173,http://127.0.0.1:5173"
).split(",")

# Lets the browser send the Authorization header (our JWT) on real requests
# after preflight succeeds. corsheaders includes this by default, but
# listing it explicitly avoids any surprises.
CORS_ALLOW_HEADERS = [
    "accept", "authorization", "content-type", "origin",
    "user-agent", "x-csrftoken", "x-requested-with",
]

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),
    'EXCEPTION_HANDLER': 'common.exception_handler.custom_exception_handler',
}

# simplejwt assumes the user model's primary key field is called "id" by
# default. Our custom User model's PK is "user_id", so we must tell it
# explicitly which field to read/encode in the token.
from datetime import timedelta

SIMPLE_JWT = {
    'USER_ID_FIELD': 'user_id',
    'USER_ID_CLAIM': 'user_id',
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=60),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=1),
}


# Internationalization
# https://docs.djangoproject.com/en/6.0/topics/i18n/

LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'UTC'

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/6.0/howto/static-files/

STATIC_URL = 'static/'

# Where generated files (notice PDFs, etc.) get saved and served from.
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# CO module — number of worker threads for the nightly notice batch.
# Matches the "10 threads" figure from the project doc.
CO_BATCH_THREAD_POOL_SIZE = config("CO_BATCH_THREAD_POOL_SIZE", default=10, cast=int)

# BI module — SFTP server the monthly payment file gets uploaded to.
# (See bi/sftp_client.py docstring for why SFTP instead of plain FTP.)
BI_SFTP_HOST = config("BI_SFTP_HOST", default="127.0.0.1")
BI_SFTP_PORT = config("BI_SFTP_PORT", default=22, cast=int)
BI_SFTP_USER = config("BI_SFTP_USER", default="bi_user")
BI_SFTP_PASSWORD = config("BI_SFTP_PASSWORD", default="")
BI_SFTP_REMOTE_DIR = config("BI_SFTP_REMOTE_DIR", default="/incoming/benefit_payments")

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# ---------------------------------------------------------------------------
# External services
# ---------------------------------------------------------------------------
# Local SSN validation service (used by the AR module to verify a citizen's
# SSN and check their state of residence before creating an application).
SSN_API_BASE_URL = config("SSN_API_BASE_URL", default="http://127.0.0.1:8001/api")
SSN_API_TIMEOUT = config("SSN_API_TIMEOUT", default=10, cast=int)

# The state code we require a citizen's record to match for eligibility.
# Adjust to whatever value the SSN service actually returns in "state"
# (e.g. "RI" if it's a state code, or "Rhode Island" if it's the full name).
IES_REQUIRED_STATE = config("IES_REQUIRED_STATE", default="RI")


# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
# Writes to both the console (so you see it live in `runserver`) and a
# rotating file (so history survives after you close the terminal).
# LOGS_DIR is created automatically if it doesn't exist.

LOGS_DIR = BASE_DIR / "logs"
LOGS_DIR.mkdir(exist_ok=True)

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "[{asctime}] {levelname} {name} - {message}",
            "style": "{",
        },
        "simple": {
            "format": "{levelname} {message}",
            "style": "{",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "simple",
            "level": "INFO",
        },
        "file": {
            "class": "logging.handlers.RotatingFileHandler",
            "filename": LOGS_DIR / "ies_app.log",
            "maxBytes": 5 * 1024 * 1024,  # 5 MB per file
            "backupCount": 5,             # keep last 5 rotated files
            "formatter": "verbose",
            "level": "INFO",
        },
        "error_file": {
            "class": "logging.handlers.RotatingFileHandler",
            "filename": LOGS_DIR / "ies_errors.log",
            "maxBytes": 5 * 1024 * 1024,
            "backupCount": 5,
            "formatter": "verbose",
            "level": "ERROR",
        },
    },
    "loggers": {
        # Our own application code logs under the "ies" logger name
        # (see logger = logging.getLogger("ies") in each module).
        "ies": {
            "handlers": ["console", "file", "error_file"],
            "level": "INFO",
            "propagate": False,
        },
        # Django's own internal logs (requests, server errors)
        "django": {
            "handlers": ["console", "file"],
            "level": "INFO",
            "propagate": False,
        },
    },
}