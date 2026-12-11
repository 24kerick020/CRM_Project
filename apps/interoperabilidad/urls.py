from django.urls import path, include

from rest_framework.routers import DefaultRouter

from . import views


app_name = "interoperabilidad"

router = DefaultRouter()

router.register(
    "estudiantes",
    views.EstudianteViewSet,
    basename="estudiantes"
)

router.register(
    "tutores",
    views.TutorViewSet,
    basename="tutores"
)

router.register(
    "asignaciones",
    views.AsignacionViewSet,
    basename="asignaciones"
)

router.register(
    "casos",
    views.CasoViewSet,
    basename="casos"
)

router.register(
    "solicitudes",
    views.SolicitudViewSet,
    basename="solicitudes"
)

router.register(
    "citas",
    views.CitaViewSet,
    basename="citas"
)

router.register(
    "sesiones",
    views.SesionViewSet,
    basename="sesiones"
)

router.register(
    "compromisos",
    views.CompromisoViewSet,
    basename="compromisos"
)

router.register(
    "derivaciones",
    views.DerivacionViewSet,
    basename="derivaciones"
)

router.register(
    "permanencia",
    views.PermanenciaViewSet,
    basename="permanencia"
)


urlpatterns = [

    path(
        "token/",
        views.ObtenerToken.as_view(),
        name="token"
    ),

    path(
        "token/refresh/",
        views.RenovarToken.as_view(),
        name="token_refresh"
    ),

    path(
        "token/blacklist/",
        views.RevocarToken.as_view(),
        name="token_blacklist"
    ),

    path(
        "",
        include(router.urls)
    ),

]