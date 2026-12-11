from django.core.exceptions import PermissionDenied

from tutoria import models as m

from tutoria.access import (
    allowed,
    manager,
    scope
)


ENCABEZADOS = [

    "Caso",

    "Estudiante ID",

    "Tipo de riesgo",

    "Nivel",

    "Estado",

    "Fecha de apertura",

]


def verificar_permiso(usuario):

    if not manager(usuario):

        raise PermissionDenied

    if not allowed(
        usuario,
        m.CasoSeguimiento,
        "view"
    ):

        raise PermissionDenied


def obtener_casos(usuario, filtros):

    verificar_permiso(usuario)

    casos = scope(
        usuario,
        m.CasoSeguimiento
    ).order_by("pk")

    if filtros.get("estado"):

        casos = casos.filter(
            estado=filtros["estado"]
        )

    if filtros.get("nivel"):

        casos = casos.filter(
            nivel_riesgo=filtros["nivel"]
        )

    if filtros.get("desde"):

        casos = casos.filter(
            fecha_apertura__gte=filtros["desde"]
        )

    if filtros.get("hasta"):

        casos = casos.filter(
            fecha_apertura__lte=filtros["hasta"]
        )

    return casos


def convertir_filas(casos):

    return [

        [

            caso.pk,

            caso.estudiante_id,

            caso.get_tipo_riesgo_display(),

            caso.get_nivel_riesgo_display(),

            caso.get_estado_display(),

            caso.fecha_apertura.strftime("%d/%m/%Y")
            if caso.fecha_apertura else "-",

        ]

        for caso in casos

    ]


def indicadores(usuario):

    verificar_permiso(usuario)

    modelos = [

        ("Estudiantes registrados", m.Estudiante),

        ("Tutores registrados", m.PerfilTutor),

        ("Asignaciones tutoriales", m.AsignacionTutoria),

        ("Solicitudes de tutoría", m.SolicitudTutoria),

        ("Citas tutoriales", m.CitaTutoria),

        ("Sesiones individuales", m.SesionTutoria),

        ("Sesiones grupales", m.SesionGrupal),

        ("Casos de seguimiento", m.CasoSeguimiento),

        ("Planes de acompañamiento", m.PlanAcompanamiento),

        ("Compromisos", m.Compromiso),

        ("Derivaciones", m.Derivacion),

        ("Encuestas de satisfacción", m.Satisfaccion),

    ]

    return [

        (nombre, scope(usuario, modelo).count())

        for nombre, modelo in modelos

        if allowed(usuario, modelo, "view")

    ]