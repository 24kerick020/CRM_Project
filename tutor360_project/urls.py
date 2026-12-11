from django.contrib import admin
from django.urls import path, include


admin.site.has_permission = lambda request: (
    request.user.is_active and request.user.is_superuser
)

admin.site.site_header = "CRM Tutoría y Acompañamiento Estudiantil"
admin.site.site_title = "CRM Estudiantil"
admin.site.index_title = "Administración técnica"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("tutoria.urls"))
]


# RUTAS TECNICAS CRM

from django.urls import path, include

urlpatterns = [

    path(
        "api/",
        include("apps.interoperabilidad.urls")
    ),

    path(
        "reportes/",
        include("apps.reportes.urls")
    ),

] + urlpatterns

# MODULOS FINALES DEL CRM

from django.urls import path, include

urlpatterns = [

    path("usuarios/", include("apps.usuarios.urls")),

    path("notificaciones/", include("apps.notificaciones.urls")),

    path("auditoria/", include("apps.auditoria.urls")),

] + urlpatterns
