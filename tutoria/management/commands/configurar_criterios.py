from django.core.management.base import BaseCommand
from tutoria.models import CriterioRiesgo, CasoSeguimiento


class Command(BaseCommand):

    help = "Configura criterios iniciales de riesgo."

    def handle(self, *args, **kwargs):

        for tipo, etiqueta in CasoSeguimiento.TipoRiesgo.choices:

            CriterioRiesgo.objects.get_or_create(
                tipo=tipo,
                defaults={
                    "nombre": etiqueta,
                    "maximo_promedio_alto": 10,
                    "maximo_promedio_medio": 13,
                    "nivel_base": "BAJO"
                }
            )

        self.stdout.write(
            self.style.SUCCESS("Criterios de riesgo configurados.")
        )
