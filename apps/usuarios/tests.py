from django.test import TestCase, Client, override_settings
from django.contrib.auth.models import User, Group
from django.core.management import call_command
from django.urls import reverse

@override_settings(ALLOWED_HOSTS=["testserver", "localhost"])
class UsuariosTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        call_command("setup_tutor_roles", verbosity=0)

        cls.admin = User.objects.create_superuser(
            "admin_usuarios",
            "admin@example.invalid",
            "TemporalPruebas12345"
        )

        cls.tutor = User.objects.create_user(
            "tutor_usuarios",
            password="TemporalPruebas12345"
        )

        cls.tutor.groups.add(
            Group.objects.get(name="Tutor_Docente")
        )

    def test_admin_accede_usuarios(self):

        self.client.force_login(self.admin)

        self.assertEqual(
            self.client.get("/usuarios/").status_code,
            200
        )

    def test_tutor_no_administra_usuarios(self):

        self.client.force_login(self.tutor)

        self.assertEqual(
            self.client.get("/usuarios/").status_code,
            403
        )

    def test_tutor_no_administra_roles(self):

        self.client.force_login(self.tutor)

        self.assertEqual(
            self.client.get("/usuarios/roles/").status_code,
            403
        )

    def test_registrar_usuario(self):

        self.client.force_login(self.admin)

        respuesta = self.client.post(
            "/usuarios/nuevo/",
            {
                "username": "alumno_nuevo",
                "first_name": "Alumno",
                "last_name": "Prueba",
                "email": "alumno@example.invalid",
                "role": "Estudiante",
                "password1": "TemporalSegura654321",
                "password2": "TemporalSegura654321",
                "is_superuser": "on",
                "is_staff": "on",
            }
        )

        self.assertEqual(respuesta.status_code, 302)

        usuario = User.objects.get(username="alumno_nuevo")

        self.assertFalse(usuario.is_superuser)
        self.assertFalse(usuario.is_staff)

        self.assertTrue(
            usuario.check_password("TemporalSegura654321")
        )

        self.assertTrue(
            usuario.groups.filter(name="Estudiante").exists()
        )

    def test_perfil(self):

        self.client.force_login(self.tutor)

        self.assertEqual(
            self.client.get("/usuarios/perfil/").status_code,
            200
        )

    def test_recuperacion(self):

        self.assertEqual(
            self.client.get(
                reverse("usuarios:password_reset")
            ).status_code,
            200
        )

    def test_csrf(self):

        cliente = Client(enforce_csrf_checks=True)

        cliente.force_login(self.admin)

        respuesta = cliente.post(
            "/usuarios/roles/restaurar/"
        )

        self.assertEqual(respuesta.status_code, 403)