from . import models as m


MODULES = {

    "estudiantes": (
        "Estudiantes",
        m.Estudiante,
        "nombre apellido dni email telefono direccion programa_estudios ciclo condicion usuario",
        "nombre apellido dni programa_estudios ciclo condicion"
    ),

    "grupos": (
        "Grupos tutoriales",
        m.GrupoTutoria,
        "nombre estudiantes",
        "nombre estudiantes"
    ),

    "asignaciones": (
        "Asignaciones tutoriales",
        m.AsignacionTutoria,
        "tutor estudiante grupo fecha_inicio fecha_fin observaciones",
        "tutor estudiante grupo fecha_inicio fecha_fin"
    ),

    "caracterizacion": (
        "Caracterización estudiantil",
        m.Caracterizacion,
        "estudiante necesidades_academicas condiciones_estudio recursos_apoyo",
        "estudiante necesidades_academicas actualizado"
    ),

    "factores": (
        "Factores de riesgo",
        m.FactorRiesgo,
        "estudiante tipo descripcion activo fecha",
        "estudiante tipo activo fecha"
    ),

    "criterios": (
        "Criterios de riesgo",
        m.CriterioRiesgo,
        "nombre tipo maximo_promedio_alto maximo_promedio_medio nivel_base activo",
        "nombre tipo maximo_promedio_alto maximo_promedio_medio nivel_base activo"
    ),

    "solicitudes": (
        "Solicitudes de tutoría",
        m.SolicitudTutoria,
        "estudiante motivo estado",
        "estudiante motivo estado fecha"
    ),

    "citas": (
        "Citas tutoriales",
        m.CitaTutoria,
        "estudiante tutor solicitud inicio fin modalidad estado",
        "estudiante tutor inicio fin modalidad estado"
    ),

    "sesiones": (
        "Sesiones individuales",
        m.SesionTutoria,
        "caso tutor motivo_sesion acuerdos modalidad duracion_minutos",
        "caso tutor motivo_sesion modalidad fecha_sesion"
    ),

    "sesiones-grupales": (
        "Sesiones grupales",
        m.SesionGrupal,
        "grupo tutor fecha tema orientaciones participantes modalidad",
        "grupo tutor tema fecha modalidad"
    ),

    "casos": (
        "Casos de seguimiento",
        m.CasoSeguimiento,
        "estudiante titulo tipo_riesgo promedio_ponderado responsable fecha_apertura",
        "estudiante titulo tipo_riesgo nivel_riesgo responsable estado"
    ),

    "planes": (
        "Planes de acompañamiento",
        m.PlanAcompanamiento,
        "caso objetivo inicio fin",
        "caso objetivo inicio fin"
    ),

    "acciones": (
        "Acciones del plan",
        m.AccionPlan,
        "plan accion responsable fecha_limite cumplida",
        "plan accion responsable fecha_limite cumplida"
    ),

    "compromisos": (
        "Compromisos estudiantiles",
        m.Compromiso,
        "caso descripcion fecha_limite",
        "caso descripcion fecha_limite estado"
    ),

    "seguimientos": (
        "Seguimiento de compromisos",
        m.Seguimiento,
        "compromiso avance estado",
        "compromiso avance estado fecha autor"
    ),

    "derivaciones": (
        "Derivaciones",
        m.Derivacion,
        "caso servicio responsable motivo",
        "caso servicio responsable estado fecha"
    ),

    "seguimiento-derivaciones": (
        "Seguimiento de derivaciones",
        m.SeguimientoDerivacion,
        "derivacion estado resultado_autorizado",
        "derivacion estado resultado_autorizado fecha"
    ),

    "alertas": (
        "Alertas",
        m.Alerta,
        "estudiante motivo atendida",
        "estudiante motivo fecha atendida"
    ),

    "cierres": (
        "Cierre de casos",
        m.CierreCaso,
        "caso resultado motivo",
        "caso resultado motivo fecha"
    ),

    "satisfaccion": (
        "Satisfacción estudiantil",
        m.Satisfaccion,
        "estudiante sesion puntuacion comentario",
        "estudiante sesion puntuacion comentario fecha"
    ),

    "permanencia": (
        "Permanencia estudiantil",
        m.Permanencia,
        "estudiante estado fecha motivo",
        "estudiante estado fecha motivo"
    ),

    "historial": (
        "Auditoría",
        m.Historial,
        "",
        "usuario entidad registro accion fecha"
    )
}
