from django.test import TestCase, override_settings
from django.contrib.auth.models import User, Group
from django.core.management import call_command

from tutoria import models as m

from .models import Notificacion
from .services import sincronizar_usuario

@override_settings(ALLOWED_HOSTS=["testserver", "localhost"])
class NotificacionesTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        call_command("setup_tutor_roles", verbosity=0)

        cls.tutor = User.objects.create_user(
            "tutor_avisos",
            password="TemporalPruebas12345"
        )

        cls.otro = User.objects.create_user(
            "otro_tutor",
            password="TemporalPruebas12345"
        )

        for usuario in (cls.tutor, cls.otro):

            usuario.groups.add(
                Group.objects.get(name="Tutor_Docente")
            )

        cls.alumno = m.Estudiante.objects.create(
            nombre="Alumno",
            apellido="Prueba",
            dni="00000801",
            email="avisos@example.invalid",
            telefono="900000000",
        )

        cls.asignacion = m.AsignacionTutoria.objects.create(
            tutor=cls.tutor.perfil_tutor,
            estudiante=cls.alumno,
        )

        cls.factor = m.FactorRiesgo.objects.create(
            estudiante=cls.alumno,
            tipo="ACADEMICO",
            descripcion="Dato ficticio",
        )

    def test_sincronizacion_sin_duplicados(self):

        sincronizar_usuario(self.tutor)
        sincronizar_usuario(self.tutor)

        self.assertEqual(
            Notificacion.objects.filter(
                destinatario=self.tutor
            ).count(),
            1
        )

    def test_bandeja_privada(self):

        sincronizar_usuario(self.tutor)

        aviso = Notificacion.objects.get(
            destinatario=self.tutor
        )

        self.client.force_login(self.otro)

        respuesta = self.client.post(
            f"/notificaciones/{aviso.pk}/leer/"
        )

        self.assertEqual(respuesta.status_code, 404)

    def test_lectura_propia(self):

        sincronizar_usuario(self.tutor)

        aviso = Notificacion.objects.get(
            destinatario=self.tutor
        )

        self.client.force_login(self.tutor)

        respuesta = self.client.post(
            f"/notificaciones/{aviso.pk}/leer/"
        )

        self.assertEqual(respuesta.status_code, 302)

        aviso.refresh_from_db()

        self.assertTrue(aviso.leida)

    def test_perdida_de_autorizacion(self):

        from django.utils import timezone

        sincronizar_usuario(self.tutor)

        self.asignacion.fecha_fin = timezone.localdate()

        self.asignacion.save(update_fields=["fecha_fin"])

        self.client.force_login(self.tutor)

        respuesta = self.client.get("/notificaciones/")

        self.assertEqual(respuesta.status_code, 200)

        self.assertNotContains(
            respuesta,
            "Factor de riesgo activo"
        )