from django.test import TestCase, override_settings

from django.contrib.auth.models import User, Group

from django.core.management import call_command

from django.core.cache import cache

from django.urls import reverse

from tutoria import models as m


@override_settings(
    ALLOWED_HOSTS=["testserver", "localhost"]
)
class IntegracionesCRMTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        call_command(
            "setup_tutor_roles",
            verbosity=0
        )

        cls.admin = User.objects.create_superuser(

            username="admin_integraciones",

            email="admin@example.invalid",

            password="TemporalPrueba12345"

        )

        cls.tutor = User.objects.create_user(

            username="tutor_integraciones",

            password="TemporalPrueba12345"

        )

        cls.tutor.groups.add(

            Group.objects.get(
                name="Tutor_Docente"
            )

        )

        cls.alumno = m.Estudiante.objects.create(

            nombre="Alumno",

            apellido="Autorizado",

            dni="00000901",

            email="alumno@example.invalid",

            telefono="900000000"

        )

        cls.privado = m.Estudiante.objects.create(

            nombre="Alumno",

            apellido="Privado",

            dni="00000902",

            email="privado@example.invalid",

            telefono="900000001"

        )

        m.AsignacionTutoria.objects.create(

            tutor=cls.tutor.perfil_tutor,

            estudiante=cls.alumno

        )

        cls.caso = m.CasoSeguimiento.objects.create(

            estudiante=cls.alumno,

            titulo="Caso autorizado",

            tipo_riesgo="ACADEMICO",

            promedio_ponderado=12,

            responsable=cls.tutor

        )

        cls.caso_privado = m.CasoSeguimiento.objects.create(

            estudiante=cls.privado,

            titulo="Caso privado",

            tipo_riesgo="ACADEMICO",

            promedio_ponderado=12

        )

    def setUp(self):

        cache.clear()


    def test_01_api_requiere_autenticacion(self):

        respuesta = self.client.get(
            "/api/estudiantes/"
        )

        self.assertEqual(
            respuesta.status_code,
            401
        )


    def test_02_obtener_jwt(self):

        respuesta = self.client.post(

            "/api/token/",

            {
                "username": "tutor_integraciones",

                "password": "TemporalPrueba12345"
            }

        )

        self.assertEqual(
            respuesta.status_code,
            200
        )

        self.assertIn(
            "access",
            respuesta.json()
        )

        self.assertIn(
            "refresh",
            respuesta.json()
        )


    def test_03_jwt_consulta_autorizada(self):

        respuesta = self.client.post(

            "/api/token/",

            {
                "username": "tutor_integraciones",

                "password": "TemporalPrueba12345"
            }

        )

        token = respuesta.json()["access"]

        resultado = self.client.get(

            "/api/estudiantes/",

            HTTP_AUTHORIZATION=f"Bearer {token}"

        )

        self.assertEqual(
            resultado.status_code,
            200
        )

        self.assertEqual(
            resultado.json()["count"],
            1
        )


    def test_04_api_expediente_privado(self):

        self.client.force_login(
            self.tutor
        )

        respuesta = self.client.get(

            f"/api/estudiantes/{self.privado.pk}/"

        )

        self.assertEqual(
            respuesta.status_code,
            404
        )


    def test_05_api_no_expone_dni(self):

        self.client.force_login(
            self.tutor
        )

        respuesta = self.client.get(
            "/api/estudiantes/"
        )

        registro = respuesta.json()["results"][0]

        self.assertNotIn(
            "dni",
            registro
        )

        self.assertNotIn(
            "direccion",
            registro
        )


    def test_06_api_no_permite_escritura(self):

        self.client.force_login(
            self.admin
        )

        respuesta = self.client.post(

            "/api/estudiantes/",

            {"nombre": "No autorizado"}

        )

        self.assertEqual(
            respuesta.status_code,
            405
        )


    def test_07_centro_reportes(self):

        self.client.force_login(
            self.admin
        )

        respuesta = self.client.get(
            "/reportes/"
        )

        self.assertEqual(
            respuesta.status_code,
            200
        )


    def test_08_reporte_pdf(self):

        self.client.force_login(
            self.admin
        )

        respuesta = self.client.get(
            "/reportes/resumen/pdf/"
        )

        self.assertEqual(
            respuesta.status_code,
            200
        )

        self.assertTrue(

            respuesta.content.startswith(
                b"%PDF"
            )

        )


    def test_09_reporte_excel(self):

        self.client.force_login(
            self.admin
        )

        respuesta = self.client.get(
            "/reportes/casos/excel/"
        )

        self.assertEqual(
            respuesta.status_code,
            200
        )

        self.assertTrue(

            respuesta.content.startswith(
                b"PK"
            )

        )


    def test_10_reporte_sin_permiso(self):

        self.client.force_login(
            self.tutor
        )

        respuesta = self.client.get(
            "/reportes/resumen/pdf/"
        )

        self.assertEqual(
            respuesta.status_code,
            403
        )


    def test_11_codigo_qr_autorizado(self):

        self.client.force_login(
            self.tutor
        )

        respuesta = self.client.get(

            f"/reportes/qr/caso/{self.caso.pk}/"

        )

        self.assertEqual(
            respuesta.status_code,
            200
        )

        self.assertEqual(

            respuesta["Content-Type"],

            "image/png"

        )

        self.assertTrue(

            respuesta.content.startswith(
                b"\x89PNG\r\n\x1a\n"
            )

        )


    def test_12_codigo_qr_privado(self):

        self.client.force_login(
            self.tutor
        )

        respuesta = self.client.get(

            f"/reportes/qr/caso/{self.caso_privado.pk}/"

        )

        self.assertEqual(
            respuesta.status_code,
            404
        )


    def test_13_dashboard_con_graficos(self):

        self.client.force_login(
            self.admin
        )

        respuesta = self.client.get(
            reverse("inicio")
        )

        self.assertEqual(
            respuesta.status_code,
            200
        )

        self.assertContains(

            respuesta,

            "crm-grafico-barras"

        )

        self.assertContains(

            respuesta,

            "crm-grafico-casos"

        )


    def test_14_fechas_invalidas_reportes(self):

        self.client.force_login(
            self.admin
        )

        respuesta = self.client.get(

            "/reportes/casos/pdf/",

            {
                "desde": "2026-12-31",

                "hasta": "2026-01-01"
            }

        )

        self.assertEqual(
            respuesta.status_code,
            400
        )