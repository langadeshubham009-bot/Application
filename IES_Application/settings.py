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
    'common',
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
STATIC_ROOT = BASE_DIR / "staticfiles"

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


# ============================================================
# LOGGING CONFIGURATION
# ============================================================
#
# WHY THIS IF/ELSE BLOCK IS REQUIRED:
#
# This application runs in two different environments:
#
# 1. LOCAL DEVELOPMENT
# 2. AWS ECS/Fargate CONTAINER

# We should NOT use exactly the same logging configuration
# in both environments because the way logs are stored is
# different.
#
# ------------------------------------------------------------
# 1. AWS ECS/FARGATE
# ------------------------------------------------------------

# ------------------------------------------------------------
# 2. LOCAL DEVELOPMENT
# ------------------------------------------------------------
#
# When running the application locally, for example:
#
#     python manage.py runserver
#
# it is useful to have:
#
#     Console logs
#          +
#     Log files
#
# Console logs help us see what is happening immediately.
#
# Log files give us historical logs even after the terminal
# is closed.
#
# Therefore, locally we use:
#
#     console
#     ies_app.log
#     ies_errors.log
#
# The log files also use RotatingFileHandler so that the files
# don't grow forever.
#
#
# ------------------------------------------------------------
# 2. AWS ECS/FARGATE
# ------------------------------------------------------------
#
# In ECS/Fargate, the container is temporary/ephemeral.
#
# A container can be stopped and replaced during:
#
#     - deployments
#     - scaling
#     - task failures
#     - health check failures
#
# Any log file stored only inside the container can therefore
# disappear when that container is removed.
#
# For example:
#
#     Container
#         |
#         └── /app/logs/ies_app.log
#
# Container stops
#         |
#         ↓
# Container removed
#         |
#         ↓
# Local log file is gone
#
#
# Therefore, inside ECS/Fargate we don't depend on local
# log files for persistent application logs.
#
# Instead:
#
#     Django/Gunicorn
#            |
#            ↓
#       stdout/stderr
#            |
#            ↓
#          Docker
#            |
#            ↓
#        ECS awslogs
#            |
#            ↓
#      CloudWatch Logs
#
# CloudWatch becomes the central place where we can view and
# retain application logs.
#
#
# ------------------------------------------------------------
# HOW RUNNING_IN_CONTAINER WORKS
# ------------------------------------------------------------
#
# Dockerfile sets:
#
#     ENV RUNNING_IN_CONTAINER=1
#
# Django reads that value here:
#
#     RUNNING_IN_CONTAINER = config(
#         "RUNNING_IN_CONTAINER",
#         default=False,
#         cast=bool
#     )
#
# Therefore:
#
#     Local machine
#         ↓
#     RUNNING_IN_CONTAINER=False
#         ↓
#     ELSE block
#         ↓
#     Console + rotating files
#
#
#     Docker/ECS
#         ↓
#     RUNNING_IN_CONTAINER=True
#         ↓
#     IF block
#         ↓
#     Console only
#         ↓
#     ECS sends logs to CloudWatch
#
#
# IMPORTANT:
# The local LOGGING configuration MUST remain INSIDE the
# ELSE block.
#
# If we define the local LOGGING configuration outside the
# ELSE block, it can overwrite the container configuration
# and the application may start writing logs to files inside
# the ECS container instead of sending them only to stdout/
# stderr.
# ============================================================


RUNNING_IN_CONTAINER = config(
    "RUNNING_IN_CONTAINER",
    default=False,
    cast=bool,
)


# ============================================================
# PRODUCTION / ECS / FARGATE LOGGING
# ============================================================
#
# When RUNNING_IN_CONTAINER=True:
#
#     Django
#        ↓
#     console
#        ↓
#     stdout/stderr
#        ↓
#     ECS awslogs
#        ↓
#     CloudWatch
#
# We intentionally DO NOT use RotatingFileHandler here.
# ============================================================

if RUNNING_IN_CONTAINER:

    LOGGING = {
        "version": 1,

        "disable_existing_loggers": False,

        "formatters": {
            "verbose": {
                "format": "[{asctime}] {levelname} {name} - {message}",
                "style": "{",
            },
        },

        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "formatter": "verbose",
                "level": "INFO",
            },
        },

        "loggers": {

            # Application logs.
            #
            # Example:
            #     logger = logging.getLogger("ies")
            #
            # These logs go to stdout/stderr.
            "ies": {
                "handlers": ["console"],
                "level": "INFO",
                "propagate": False,
            },

            # Django's own logs.
            #
            # These also go to stdout/stderr so ECS can capture
            # them and send them to CloudWatch.
            "django": {
                "handlers": ["console"],
                "level": "INFO",
                "propagate": False,
            },
        },
    }


# ============================================================
# LOCAL DEVELOPMENT LOGGING
# ============================================================
#
# When RUNNING_IN_CONTAINER=False:
#
#     Django
#        |
#        +------> Console
#        |
#        +------> ies_app.log
#        |
#        └------> ies_errors.log
#
# This configuration is useful during local development because
# we want both real-time console output and persistent local
# log history.
# ============================================================

else:

    # Create the logs directory if it doesn't already exist.
    #
    # Example:
    #
    #     project/
    #         logs/
    #             ies_app.log
    #             ies_errors.log
    #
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

            # Logs appear directly in the terminal.
            "console": {
                "class": "logging.StreamHandler",
                "formatter": "simple",
                "level": "INFO",
            },

            # General application logs.
            #
            # RotatingFileHandler prevents one log file from
            # growing indefinitely.
            "file": {
                "class": "logging.handlers.RotatingFileHandler",
                "filename": LOGS_DIR / "ies_app.log",

                # Maximum size of one log file = 5 MB.
                "maxBytes": 5 * 1024 * 1024,

                # Keep the previous 5 log files.
                "backupCount": 5,

                "formatter": "verbose",
                "level": "INFO",
            },

            # Error logs only.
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

            # Our application logs.
            #
            # Example:
            #
            #     logger = logging.getLogger("ies")
            #
            # These logs go to:
            #
            #     Console
            #     ies_app.log
            #     ies_errors.log
            #
            "ies": {
                "handlers": [
                    "console",
                    "file",
                    "error_file",
                ],
                "level": "INFO",
                "propagate": False,
            },

            # Django's internal logs.
            #
            # These go to:
            #
            #     Console
            #     ies_app.log
            #
            "django": {
                "handlers": [
                    "console",
                    "file",
                ],
                "level": "INFO",
                "propagate": False,
            },
        },
}