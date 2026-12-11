from django.contrib import admin
from . import models as m


class CasoSeguimientoInline(admin.TabularInline):
    model = m.CasoSeguimiento
    extra = 0
    can_delete = False


@admin.register(m.Estudiante)
class EstudianteAdmin(admin.ModelAdmin):

    list_display = (
        "nombre", "apellido", "dni",
        "email", "programa_estudios", "condicion"
    )

    list_filter = ("programa_estudios", "condicion")
    search_fields = ("dni", "apellido", "email")
    inlines = [CasoSeguimientoInline]

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(m.CasoSeguimiento)
class CasoSeguimientoAdmin(admin.ModelAdmin):

    list_display = (
        "titulo", "estudiante", "tipo_riesgo",
        "nivel_riesgo", "estado", "responsable"
    )

    list_filter = ("tipo_riesgo", "nivel_riesgo", "estado")
    search_fields = ("titulo", "estudiante__dni")

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(m.SesionTutoria)
class SesionTutoriaAdmin(admin.ModelAdmin):

    list_display = (
        "caso", "tutor", "motivo_sesion",
        "duracion_minutos", "fecha_sesion"
    )

    list_filter = ("fecha_sesion", "tutor")

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(m.PerfilTutor)
class PerfilTutorAdmin(admin.ModelAdmin):

    list_display = (
        "usuario", "codigo_docente",
        "especialidad", "telefono_institucional"
    )

    search_fields = (
        "codigo_docente",
        "usuario__username",
        "usuario__last_name"
    )

    def has_delete_permission(self, request, obj=None):
        return False


class ConsultaAdmin(admin.ModelAdmin):

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


for modelo in (
    m.GrupoTutoria,
    m.AsignacionTutoria,
    m.Caracterizacion,
    m.FactorRiesgo,
    m.CriterioRiesgo,
    m.SolicitudTutoria,
    m.CitaTutoria,
    m.SesionGrupal,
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
):
    admin.site.register(modelo, ConsultaAdmin)
