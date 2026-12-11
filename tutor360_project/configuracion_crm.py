from pathlib import Path
from datetime import timedelta

from decouple import Config, RepositoryEnv, Csv
from django.core.exceptions import ImproperlyConfigured


BASE_DIR = Path(__file__).resolve().parent.parent

config = Config(
    RepositoryEnv(str(BASE_DIR / ".env"))
)


# SEGURIDAD

SECRET_KEY = config("SECRET_KEY")

DEBUG = config(
    "DEBUG",
    default=False,
    cast=bool
)

ALLOWED_HOSTS = config(
    "ALLOWED_HOSTS",
    default="localhost,127.0.0.1",
    cast=Csv()
)

JWT_SIGNING_KEY = config("JWT_SIGNING_KEY")

if len(SECRET_KEY) < 50:
    raise ImproperlyConfigured(
        "SECRET_KEY debe contener una clave segura."
    )

if len(JWT_SIGNING_KEY) < 50:
    raise ImproperlyConfigured(
        "JWT_SIGNING_KEY debe contener una clave segura."
    )

if SECRET_KEY == JWT_SIGNING_KEY:
    raise ImproperlyConfigured(
        "Las claves de Django y JWT deben ser diferentes."
    )


# BASE DE DATOS: EXCLUSIVAMENTE SQLITE

DATABASES = {

    "default": {

        "ENGINE": "django.db.backends.sqlite3",

        "NAME": BASE_DIR / "db.sqlite3",

        "OPTIONS": {
            "timeout": 20,
        },

    }

}


# DJANGO REST FRAMEWORK

REST_FRAMEWORK = {

    "DEFAULT_AUTHENTICATION_CLASSES": [

        "rest_framework_simplejwt.authentication.JWTAuthentication",

        "rest_framework.authentication.SessionAuthentication",

    ],

    "DEFAULT_PERMISSION_CLASSES": [

        "rest_framework.permissions.IsAuthenticated",

    ],

    "DEFAULT_PAGINATION_CLASS":
        "rest_framework.pagination.PageNumberPagination",

    "PAGE_SIZE": 20,

    "DEFAULT_THROTTLE_CLASSES": [

        "rest_framework.throttling.AnonRateThrottle",

        "rest_framework.throttling.UserRateThrottle",

    ],

    "DEFAULT_THROTTLE_RATES": {

        "anon": "30/minute",

        "user": "120/minute",

        "token": "10/minute",

    },

}


# SIMPLE JWT

SIMPLE_JWT = {

    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=15),

    "REFRESH_TOKEN_LIFETIME": timedelta(hours=8),

    "ROTATE_REFRESH_TOKENS": True,

    "BLACKLIST_AFTER_ROTATION": True,

    "UPDATE_LAST_LOGIN": False,

    "AUTH_HEADER_TYPES": ("Bearer",),

    "SIGNING_KEY": JWT_SIGNING_KEY,

    "ALGORITHM": "HS256",

}