from statistics import median
from time import perf_counter

from django.conf import settings
from django.test import Client
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

class Command(BaseCommand):

    help = "Mide el tiempo de procesamiento local del CRM."

    def handle(self, *args, **kwargs):

        if not settings.DEBUG:

            raise CommandError(
                "Utilice este comando solamente en desarrollo."
            )

        usuario = User.objects.filter(
            is_active=True,
            is_superuser=True
        ).first()

        if not usuario:

            raise CommandError(
                "Se requiere un superusuario activo."
            )

        rutas = [

            "/",
            "/estudiantes/",
            "/tutores/",
            "/asignaciones/",
            "/casos/",
            "/planes/",
            "/compromisos/",
            "/derivaciones/",
            "/usuarios/",
            "/usuarios/roles/",
            "/usuarios/perfil/",
            "/notificaciones/",
            "/auditoria/",
            "/reportes/",
            "/reportes/resumen/pdf/",
            "/reportes/resumen/excel/",
            "/api/estudiantes/",

        ]

        fallos = 0

        cliente = Client(HTTP_HOST="localhost")

        with transaction.atomic():

            cliente.force_login(usuario)

            for ruta in rutas:

                tiempos = []
                codigos = []

                for intento in range(5):

                    inicio = perf_counter()

                    respuesta = cliente.get(ruta)

                    tiempos.append(
                        perf_counter() - inicio
                    )

                    codigos.append(respuesta.status_code)

                correcto = (
                    max(tiempos) < 3
                    and all(codigo == 200 for codigo in codigos)
                )

                if not correcto:
                    fallos += 1

                estado = "OK" if correcto else "REVISAR"

                self.stdout.write(
                    f"[{estado}] {ruta} | "
                    f"Mediana: {median(tiempos):.3f}s | "
                    f"Maximo: {max(tiempos):.3f}s | "
                    f"HTTP: {codigos}"
                )

            cliente.logout()

            transaction.set_rollback(True)

        self.stdout.write(
            f"Rutas comprobadas: {len(rutas)}"
        )

        if fallos:

            raise CommandError(
                f"{fallos} rutas requieren revision."
            )

        self.stdout.write(
            self.style.SUCCESS(
                "Todas las rutas cumplen la prueba local."
            )
        )