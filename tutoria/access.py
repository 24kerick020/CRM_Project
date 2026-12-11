from django.db.models import Q
from django.contrib.auth.models import User
from . import models as m


MANAGERS = {
    "Administrador",
    "Responsable_Tutoria",
    "Coordinador_Tutoria"
}

TUTOR = "Tutor_Docente"
STUDENT = "Estudiante"
WELFARE = "Bienestar_Estudiantil"


def roles(usuario):
    if not usuario.is_authenticated:
        return set()

    return set(
        usuario.groups.values_list("name", flat=True)
    )


def manager(usuario):
    return (
        usuario.is_active and
        (
            usuario.is_superuser or
            bool(roles(usuario) & MANAGERS)
        )
    )


def docentes():
    return User.objects.filter(
        is_active=True,
        groups__name=TUTOR
    ).distinct()


def estudiantes(usuario):
    if manager(usuario):
        return m.Estudiante.objects.all()

    consulta = Q(pk__in=[])

    if TUTOR in roles(usuario):
        consulta |= Q(
            asignaciones_tutoria__tutor__usuario=usuario,
            asignaciones_tutoria__fecha_fin__isnull=True
        )

        consulta |= Q(
            grupos_tutoria__asignaciones__tutor__usuario=usuario,
            grupos_tutoria__asignaciones__fecha_fin__isnull=True
        )

    if STUDENT in roles(usuario):
        consulta |= Q(usuario=usuario)

    return m.Estudiante.objects.filter(consulta).distinct()


PATHS = {
    m.Estudiante: "pk",
    m.Caracterizacion: "estudiante_id",
    m.FactorRiesgo: "estudiante_id",
    m.SolicitudTutoria: "estudiante_id",
    m.CitaTutoria: "estudiante_id",
    m.CasoSeguimiento: "estudiante_id",
    m.SesionTutoria: "caso__estudiante_id",
    m.PlanAcompanamiento: "caso__estudiante_id",
    m.AccionPlan: "plan__caso__estudiante_id",
    m.Compromiso: "caso__estudiante_id",
    m.Seguimiento: "compromiso__caso__estudiante_id",
    m.Derivacion: "caso__estudiante_id",
    m.SeguimientoDerivacion: "derivacion__caso__estudiante_id",
    m.Alerta: "estudiante_id",
    m.CierreCaso: "caso__estudiante_id",
    m.Satisfaccion: "estudiante_id",
    m.Permanencia: "estudiante_id"
}


def scope(usuario, modelo):

    registros = modelo.objects.all()

    if not usuario.is_active:
        return registros.none()

    if modelo is m.PerfilTutor:
        registros = registros.filter(
            usuario__groups__name=TUTOR
        ).distinct()

    if manager(usuario):
        return registros

    grupos = roles(usuario)

    if modelo is m.Estudiante:
        return estudiantes(usuario)

    if modelo is m.CriterioRiesgo:
        return registros if TUTOR in grupos else registros.none()

    if modelo is m.PerfilTutor:
        return registros.filter(usuario=usuario) if TUTOR in grupos else registros.none()

    if modelo is m.GrupoTutoria:
        if TUTOR in grupos:
            return registros.filter(
                asignaciones__tutor__usuario=usuario,
                asignaciones__fecha_fin__isnull=True
            ).distinct()

        return registros.none()

    if modelo is m.AsignacionTutoria:
        if TUTOR in grupos:
            return registros.filter(tutor__usuario=usuario)

        return registros.none()

    if modelo is m.SesionGrupal:
        if TUTOR in grupos:
            return registros.filter(
                grupo__in=scope(usuario, m.GrupoTutoria),
                tutor=usuario
            )

        return registros.none()

    consulta = Q(pk__in=[])

    if TUTOR in grupos and modelo in PATHS:
        if modelo is not m.Satisfaccion:
            consulta |= Q(**{
                PATHS[modelo] + "__in":
                estudiantes(usuario).values("pk")
            })

    if STUDENT in grupos:
        if modelo in (
            m.SolicitudTutoria,
            m.CitaTutoria,
            m.Satisfaccion
        ):
            consulta |= Q(estudiante__usuario=usuario)

    if WELFARE in grupos:
        if modelo is m.Derivacion:
            consulta |= Q(responsable=usuario)

        if modelo is m.SeguimientoDerivacion:
            consulta |= Q(derivacion__responsable=usuario)

    return registros.filter(consulta).distinct()


def allowed(usuario, modelo, accion):

    if not usuario.is_authenticated or not usuario.is_active:
        return False

    permiso = f"tutoria.{accion}_{modelo._meta.model_name}"

    return usuario.has_perm(permiso) and (
        manager(usuario) or
        bool(roles(usuario) & {TUTOR, STUDENT, WELFARE})
    )
