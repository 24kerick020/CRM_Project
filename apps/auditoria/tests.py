from django.test import TestCase, override_settings
from django.contrib.auth.models import User
from django.core.management import call_command
from django.utils import timezone

from tutoria import models as m

from .models import EventoAuditoria

@override_settings(ALLOWED_HOSTS=["testserver", "localhost"])
class AuditoriaTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        call_command("setup_tutor_roles", verbosity=0)

        cls.admin = User.objects.create_superuser(
            "admin_auditoria",
            "admin@example.invalid",
            "TemporalPruebas12345"
        )

        cls.alumno = m.Estudiante.objects.create(
            nombre="Alumno",
            apellido="Auditoria",
            dni="00000802",
            email="auditoria@example.invalid",
            telefono="900000000",
        )

    def test_registro_inicio_sesion(self):

        self.client.force_login(self.admin)

        self.assertTrue(
            EventoAuditoria.objects.filter(
                actor=self.admin,
                accion="INICIAR_SESION"
            ).exists()
        )

    def test_auditoria_creacion(self):

        self.client.force_login(self.admin)

        respuesta = self.client.post(
            "/factores/nuevo/",
            {
                "estudiante": self.alumno.pk,
                "tipo": "ACADEMICO",
                "descripcion": "Dato ficticio",
                "activo": "on",
                "fecha": timezone.localdate(),
            }
        )

        self.assertEqual(respuesta.status_code, 302)

        self.assertTrue(
            EventoAuditoria.objects.filter(
                actor=self.admin,
                entidad="tutoria.factorriesgo",
                accion="CREAR",
            ).exists()
        )

    def test_contenido_html_escapado(self):

        factor = m.FactorRiesgo.objects.create(
            estudiante=self.alumno,
            tipo="ACADEMICO",
            descripcion="<script>alert(1)</script>",
        )

        self.client.force_login(self.admin)

        respuesta = self.client.get(
            f"/factores/{factor.pk}/"
        )

        self.assertEqual(respuesta.status_code, 200)

        self.assertNotContains(
            respuesta,
            "<script>alert(1)</script>"
        )

        self.assertContains(
            respuesta,
            "&lt;script&gt;"
        )