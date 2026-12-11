from django.contrib.auth.models import Group, Permission, User
from django.core.management.base import BaseCommand
from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from getpass import getpass
from tutoria import models as m


ALL = [
    m.Estudiante,
    m.PerfilTutor,
    m.GrupoTutoria,
    m.AsignacionTutoria,
    m.Caracterizacion,
    m.FactorRiesgo,
    m.CriterioRiesgo,
    m.SolicitudTutoria,
    m.CitaTutoria,
    m.SesionTutoria,
    m.SesionGrupal,
    m.CasoSeguimiento,
    m.PlanAcompanamiento,
    m.AccionPlan,
    m.Compromiso,
    m.Seguimiento,
    m.Derivacion,
    m.SeguimientoDerivacion,
    m.Alerta,
    m.CierreCaso,
    m.Satisfaccion,
    m.Permanencia,
    m.Historial
]


IMMUTABLE = {
    m.Seguimiento,
    m.SeguimientoDerivacion,
    m.CierreCaso,
    m.Historial,
    m.Permanencia,
    m.Satisfaccion
}


ROLES = {

    nombre: {
        modelo: (
            ["view"]
            if modelo is m.Historial
            else ["view", "add"]
            if modelo in IMMUTABLE
            else ["view", "add", "change"]
        )
        for modelo in ALL
    }

    for nombre in (
        "Administrador",
        "Responsable_Tutoria",
        "Coordinador_Tutoria"
    )
}


for permisos in ROLES.values():
    permisos[m.Satisfaccion] = ["view"]


ROLES["Tutor_Docente"] = {

    modelo: ["view", "add", "change"]

    for modelo in (
        m.Caracterizacion,
        m.FactorRiesgo,
        m.CasoSeguimiento,
        m.CitaTutoria,
        m.SesionTutoria,
        m.SesionGrupal,
        m.PlanAcompanamiento,
        m.AccionPlan,
        m.Compromiso,
        m.Derivacion,
        m.Alerta
    )
}


ROLES["Tutor_Docente"].update({

    modelo: ["view"]

    for modelo in (
        m.Estudiante,
        m.PerfilTutor,
        m.GrupoTutoria,
        m.AsignacionTutoria,
        m.CriterioRiesgo,
        m.SeguimientoDerivacion
    )
})


ROLES["Tutor_Docente"].update({
    m.SolicitudTutoria: ["view", "change"],
    m.Seguimiento: ["view", "add"],
    m.CierreCaso: ["view", "add"]
})


ROLES["Estudiante"] = {
    m.SolicitudTutoria: ["view", "add"],
    m.CitaTutoria: ["view"],
    m.Satisfaccion: ["view", "add"]
}


ROLES["Bienestar_Estudiantil"] = {
    m.Derivacion: ["view"],
    m.SeguimientoDerivacion: ["view", "add"]
}


USUARIOS_PRUEBA = [
    ("responsable_demo", "Responsable_Tutoria"),
    ("tutor_demo", "Tutor_Docente"),
    ("coordinador_demo", "Coordinador_Tutoria"),
    ("administrador_demo", "Administrador"),
    ("estudiante_demo", "Estudiante"),
    ("bienestar_demo", "Bienestar_Estudiantil")
]


class Command(BaseCommand):

    help = "Configura los seis roles institucionales."

    def add_arguments(self, parser):
        parser.add_argument("--demo", action="store_true")

    @transaction.atomic
    def handle(self, *args, **options):

        for nombre, configuracion in ROLES.items():

            grupo, _ = Group.objects.get_or_create(
                name=nombre
            )

            permisos = []

            for modelo, acciones in configuracion.items():

                for accion in acciones:

                    permiso = Permission.objects.get(
                        content_type__app_label="tutoria",
                        content_type__model=modelo._meta.model_name,
                        codename=f"{accion}_{modelo._meta.model_name}"
                    )

                    permisos.append(permiso)

            grupo.permissions.set(permisos)

            self.stdout.write(
                f"{nombre}: {grupo.permissions.count()} permisos"
            )

        for usuario in User.objects.all():
            m.PerfilTutor.objects.get_or_create(usuario=usuario)

        if options["demo"]:

            password = getpass(
                "Contraseña para las nuevas cuentas de prueba: "
            )

            validate_password(password)

            for username, role in USUARIOS_PRUEBA:

                usuario, creado = User.objects.get_or_create(
                    username=username,
                    defaults={
                        "email": f"{username}@example.invalid"
                    }
                )

                if creado:
                    usuario.set_password(password)
                    usuario.save()

                usuario.groups.add(
                    Group.objects.get(name=role)
                )

                perfil, _ = m.PerfilTutor.objects.get_or_create(
                    usuario=usuario
                )

                if role == "Tutor_Docente":

                    if not perfil.codigo_docente:
                        perfil.codigo_docente = f"DOC-{usuario.pk:04d}"
                        perfil.save()

                if role == "Estudiante":

                    if not m.Estudiante.objects.filter(
                        usuario=usuario
                    ).exists():

                        m.Estudiante.objects.get_or_create(
                            dni="00000099",
                            defaults={
                                "nombre": "Estudiante",
                                "apellido": "Demo",
                                "email": "estudiante_demo@example.invalid",
                                "telefono": "900000000",
                                "usuario": usuario
                            }
                        )

        self.stdout.write(
            self.style.SUCCESS("Roles actualizados correctamente.")
        )
