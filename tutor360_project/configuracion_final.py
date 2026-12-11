from .configuracion_crm import config


def configurar_correo(namespace):

    # ELIMINAR CONFIGURACIONES OBSOLETAS DE DJANGO

    antiguas = (
        "EMAIL_BACKEND",
        "EMAIL_HOST",
        "EMAIL_HOST_PASSWORD",
        "EMAIL_HOST_USER",
        "EMAIL_PORT",
        "EMAIL_TIMEOUT",
        "EMAIL_USE_TLS",
        "EMAIL_USE_SSL",
        "EMAIL_SSL_CERTFILE",
        "EMAIL_SSL_KEYFILE",
        "EMAIL_FILE_PATH",
    )

    for nombre in antiguas:
        namespace.pop(nombre, None)


    # CONFIGURACION MODERNA DE CORREO: DJANGO 6.1

    if namespace["DEBUG"]:

        mailer = {

            "BACKEND":
                "django.core.mail.backends.console.EmailBackend",

        }

    else:

        mailer = {

            "BACKEND":
                "django.core.mail.backends.smtp.EmailBackend",

            "OPTIONS": {

                "host": config(
                    "EMAIL_HOST",
                    default="localhost"
                ),

                "port": config(
                    "EMAIL_PORT",
                    default=587,
                    cast=int
                ),

                "username": config(
                    "EMAIL_HOST_USER",
                    default=""
                ),

                "password": config(
                    "EMAIL_HOST_PASSWORD",
                    default=""
                ),

                "use_tls": True,

                "use_ssl": False,

                "timeout": 10,

            },

        }

    mailers = dict(namespace.get("MAILERS") or {})

    mailers["default"] = mailer

    namespace["MAILERS"] = mailers

    namespace["DEFAULT_FROM_EMAIL"] = config(
        "DEFAULT_FROM_EMAIL",
        default="crm@localhost"
    ) or "crm@localhost"

    namespace["PASSWORD_RESET_TIMEOUT"] = 1800


def configurar(namespace):

    # APLICACIONES DEL CRM

    aplicaciones = namespace["INSTALLED_APPS"]

    for app in (

        "apps.usuarios.apps.UsuariosConfig",

        "apps.notificaciones.apps.NotificacionesConfig",

        "apps.auditoria.apps.AuditoriaConfig",

    ):

        if app not in aplicaciones:

            aplicaciones.append(app)


    # MIDDLEWARE DE AUDITORIA

    middleware = namespace["MIDDLEWARE"]

    auditoria = (
        "apps.auditoria.middleware.AuditoriaMiddleware"
    )

    if auditoria not in middleware:

        posicion = middleware.index(

            "django.contrib.auth.middleware.AuthenticationMiddleware"

        )

        middleware.insert(
            posicion + 1,
            auditoria
        )


    # CONTADOR DE NOTIFICACIONES

    procesadores = namespace["TEMPLATES"][0]["OPTIONS"][
        "context_processors"
    ]

    contador = (
        "apps.notificaciones.context_processors.contador"
    )

    if contador not in procesadores:

        procesadores.append(contador)


    # SEGURIDAD JWT

    namespace["SIMPLE_JWT"]["CHECK_REVOKE_TOKEN"] = True


    # CONFIGURACION MODERNA DE CORREO

    configurar_correo(namespace)