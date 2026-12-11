from django.test import TestCase, override_settings
from django.contrib.auth.models import User, Group
from django.core.management import call_command
from django.utils import timezone

from . import models as m
from .modules import MODULES


@override_settings(ALLOWED_HOSTS=["testserver", "localhost"])
class CRMTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        call_command("setup_tutor_roles", verbosity=0)
        call_command("configurar_criterios", verbosity=0)

        cls.admin = User.objects.create_superuser(
            "root", "root@example.invalid", "testpass1234"
        )

        def cuenta(nombre, rol):

            usuario = User.objects.create_user(
                nombre,
                password="testpass1234"
            )

            usuario.groups.add(Group.objects.get(name=rol))

            return usuario

        cls.tutor = cuenta("tutor", "Tutor_Docente")
        cls.otro = cuenta("otro", "Tutor_Docente")
        cls.alumno = cuenta("alumno", "Estudiante")
        cls.bienestar = cuenta("bienestar", "Bienestar_Estudiantil")

        cls.e = m.Estudiante.objects.create(
            nombre="Estudiante",
            apellido="Prueba",
            dni="00000001",
            email="a@example.invalid",
            telefono="900000000",
            usuario=cls.alumno
        )

        cls.e2 = m.Estudiante.objects.create(
            nombre="Privado",
            apellido="Otro",
            dni="00000002",
            email="b@example.invalid",
            telefono="900000001"
        )

        m.AsignacionTutoria.objects.create(
            tutor=cls.tutor.perfil_tutor,
            estudiante=cls.e
        )

        cls.c = m.CasoSeguimiento.objects.create(
            estudiante=cls.e,
            titulo="Caso prueba",
            tipo_riesgo="ACADEMICO",
            promedio_ponderado=12,
            responsable=cls.tutor
        )

        cls.c2 = m.CasoSeguimiento.objects.create(
            estudiante=cls.e2,
            titulo="Caso privado",
            tipo_riesgo="ACADEMICO",
            promedio_ponderado=12,
            responsable=cls.otro
        )

        cls.sesion = m.SesionTutoria.objects.create(
            caso=cls.c,
            tutor=cls.tutor,
            motivo_sesion="Prueba",
            acuerdos="Acuerdos de prueba"
        )

        cls.compromiso = m.Compromiso.objects.create(
            caso=cls.c,
            descripcion="Actividad",
            fecha_limite=timezone.localdate()
        )

        cls.derivacion = m.Derivacion.objects.create(
            caso=cls.c,
            servicio="Bienestar",
            responsable=cls.bienestar,
            motivo="Prueba"
        )

    def test_01_listados_y_formularios(self):

        self.client.force_login(self.admin)

        self.assertEqual(self.client.get("/").status_code, 200)

        for slug, (_, modelo, campos, columnas) in MODULES.items():

            with self.subTest(slug=slug):

                self.assertEqual(
                    self.client.get(f"/{slug}/").status_code,
                    200
                )

                if campos:

                    self.assertEqual(
                        self.client.get(f"/{slug}/nuevo/").status_code,
                        200
                    )

        self.assertEqual(
            self.client.get("/tutores/nuevo/").status_code,
            200
        )

    def test_02_acceso_anonimo(self):

        self.assertEqual(
            self.client.get("/estudiantes/").status_code,
            302
        )

    def test_03_confidencialidad(self):

        self.client.force_login(self.tutor)

        self.assertContains(
            self.client.get("/estudiantes/"),
            "Prueba"
        )

        self.assertNotContains(
            self.client.get("/estudiantes/"),
            "Privado"
        )

        self.assertEqual(
            self.client.get(
                f"/estudiantes/{self.e2.pk}/"
            ).status_code,
            404
        )

        self.assertEqual(
            self.client.get(
                f"/casos/{self.c2.pk}/historial/"
            ).status_code,
            404
        )

        self.assertEqual(
            self.client.get("/admin/").status_code,
            302
        )

    def test_04_registro_no_autorizado(self):

        self.client.force_login(self.tutor)

        self.client.post("/factores/nuevo/", {
            "estudiante": self.e2.pk,
            "tipo": "ACADEMICO",
            "descripcion": "No autorizado",
            "activo": "on",
            "fecha": timezone.localdate()
        })

        self.assertEqual(m.FactorRiesgo.objects.count(), 0)

    def test_05_solicitud_estudiantil(self):

        self.client.force_login(self.alumno)

        respuesta = self.client.post("/solicitudes/nuevo/", {
            "estudiante": self.e.pk,
            "motivo": "Necesito orientación",
            "estado": "ACEPTADA"
        })

        self.assertEqual(respuesta.status_code, 302)

        self.assertEqual(
            m.SolicitudTutoria.objects.get().estado,
            "PENDIENTE"
        )

        self.assertEqual(
            self.client.get("/casos/").status_code,
            403
        )

    def test_06_satisfaccion(self):

        self.client.force_login(self.alumno)

        respuesta = self.client.post("/satisfaccion/nuevo/", {
            "estudiante": self.e.pk,
            "sesion": self.sesion.pk,
            "puntuacion": 5,
            "comentario": "Buena orientación"
        })

        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(m.Satisfaccion.objects.count(), 1)

    def test_07_seguimiento(self):

        self.client.force_login(self.tutor)

        respuesta = self.client.post("/seguimientos/nuevo/", {
            "compromiso": self.compromiso.pk,
            "avance": "Actividad completada",
            "estado": "CUMPLIDO"
        })

        self.assertEqual(respuesta.status_code, 302)

        self.compromiso.refresh_from_db()

        self.assertEqual(self.compromiso.estado, "CUMPLIDO")

    def test_08_bienestar(self):

        self.client.force_login(self.bienestar)

        self.assertEqual(
            self.client.get("/casos/").status_code,
            403
        )

        respuesta = self.client.post(
            "/seguimiento-derivaciones/nuevo/",
            {
                "derivacion": self.derivacion.pk,
                "estado": "ATENDIDA",
                "resultado_autorizado": "Atención realizada"
            }
        )

        self.assertEqual(respuesta.status_code, 302)

        self.derivacion.refresh_from_db()

        self.assertEqual(self.derivacion.estado, "ATENDIDA")

    def test_09_alertas(self):

        self.client.force_login(self.tutor)

        self.client.post("/alertas/actualizar/")
        self.client.post("/alertas/actualizar/")

        self.assertEqual(m.Alerta.objects.count(), 1)

    def test_10_clasificacion(self):

        self.client.force_login(self.admin)

        respuesta = self.client.post("/casos/nuevo/", {
            "estudiante": self.e.pk,
            "titulo": "Nuevo caso",
            "tipo_riesgo": "ACADEMICO",
            "promedio_ponderado": "8",
            "responsable": self.tutor.pk,
            "fecha_apertura": timezone.localdate()
        })

        self.assertEqual(respuesta.status_code, 302)

        self.assertEqual(
            m.CasoSeguimiento.objects.get(
                titulo="Nuevo caso"
            ).nivel_riesgo,
            "ALTO"
        )

    def test_11_cierre(self):

        self.client.force_login(self.admin)

        self.derivacion.estado = "ATENDIDA"
        self.derivacion.save()

        respuesta = self.client.post("/cierres/nuevo/", {
            "caso": self.c.pk,
            "resultado": "Objetivos alcanzados",
            "motivo": "Compromisos cumplidos"
        })

        self.assertEqual(respuesta.status_code, 302)

        self.c.refresh_from_db()

        self.assertEqual(self.c.estado, "CERRADO")

    def test_12_asignacion_duplicada(self):

        self.client.force_login(self.admin)

        self.client.post("/asignaciones/nuevo/", {
            "tutor": self.tutor.perfil_tutor.pk,
            "estudiante": self.e.pk,
            "fecha_inicio": timezone.localdate()
        })

        self.assertEqual(m.AsignacionTutoria.objects.count(), 1)
