from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.models import User
from django.db import transaction
from django.utils import timezone
from faker import Faker
from tutoria import models as m


class Command(BaseCommand):

    help = "Genera datos ficticios reproducibles para el CRM."

    @transaction.atomic
    def handle(self, *args, **kwargs):

        tutor = User.objects.filter(
            groups__name="Tutor_Docente",
            is_active=True
        ).first()

        if tutor is None:
            raise CommandError("Primero debe registrar un tutor.")

        fake = Faker("es_MX")
        Faker.seed(2026)

        alumnos = []

        for i in range(10):

            estudiante, _ = m.Estudiante.objects.get_or_create(
                dni=f"000001{i:02d}",
                defaults={
                    "nombre": fake.first_name(),
                    "apellido": fake.last_name(),
                    "email": f"alumno{i}@example.invalid",
                    "telefono": "900000000"
                }
            )

            alumnos.append(estudiante)

            m.AsignacionTutoria.objects.get_or_create(
                estudiante=estudiante,
                fecha_fin=None,
                defaults={
                    "tutor": tutor.perfil_tutor
                }
            )

        casos = []

        for i in range(15):

            caso, _ = m.CasoSeguimiento.objects.get_or_create(
                estudiante=alumnos[i % 10],
                titulo=f"DEMO Caso {i + 1}",
                defaults={
                    "tipo_riesgo": "ACADEMICO",
                    "nivel_riesgo": "MEDIO",
                    "fecha_apertura": timezone.localdate(),
                    "promedio_ponderado": 12,
                    "responsable": tutor
                }
            )

            casos.append(caso)

        for i in range(20):

            m.SesionTutoria.objects.get_or_create(
                caso=casos[i % 15],
                motivo_sesion=f"DEMO Sesión {i + 1}",
                defaults={
                    "tutor": tutor,
                    "acuerdos": "Ejemplo ficticio de orientación."
                }
            )

        self.stdout.write(
            self.style.SUCCESS(
                "Datos de demostración preparados. No se eliminaron registros."
            )
        )
