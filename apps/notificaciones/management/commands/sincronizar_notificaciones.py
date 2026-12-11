from django.core.management.base import BaseCommand
from django.contrib.auth.models import User

from apps.notificaciones.services import sincronizar_usuario
from apps.notificaciones.models import Notificacion

class Command(BaseCommand):

    help = "Genera avisos individuales autorizados."

    def handle(self, *args, **kwargs):

        total = 0

        for usuario in User.objects.filter(
            is_active=True
        ).iterator():

            total += sincronizar_usuario(usuario)

        Notificacion.objects.filter(
            destinatario__is_active=False,
            vigente=True,
        ).update(vigente=False)

        self.stdout.write(
            self.style.SUCCESS(
                f"Notificaciones nuevas: {total}"
            )
        )