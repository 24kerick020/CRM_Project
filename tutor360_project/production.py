from .settings import *
from .configuracion_crm import config
from .configuracion_final import configurar_correo
from decouple import Csv


DEBUG = False

ALLOWED_HOSTS = config(
    "ALLOWED_HOSTS",
    cast=Csv()
)

CSRF_TRUSTED_ORIGINS = config(
    "CSRF_TRUSTED_ORIGINS",
    cast=Csv()
)

SECURE_SSL_REDIRECT = True

SESSION_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_SECURE = True

SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"

X_FRAME_OPTIONS = "DENY"

SECURE_PROXY_SSL_HEADER = (
    "HTTP_X_FORWARDED_PROTO",
    "https"
)

SECURE_HSTS_SECONDS = config(
    "SECURE_HSTS_SECONDS",
    default=0,
    cast=int
)

STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_ROOT = BASE_DIR / "media"
MEDIA_URL = "/media/"


# API REST

REST_FRAMEWORK = {
    **REST_FRAMEWORK,

    "DEFAULT_RENDERER_CLASSES": [
        "rest_framework.renderers.JSONRenderer"
    ]
}


# SIMPLE JWT

SIMPLE_JWT = {
    **SIMPLE_JWT,

    "SIGNING_KEY": config("JWT_SIGNING_KEY")
}


# CORREO COMPATIBLE CON DJANGO 6.1

configurar_correo(globals())