from django.urls import path
from django.contrib.auth import views as auth_views
from . import views


urlpatterns = [

    path("", views.inicio, name="inicio"),

    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="tutoria/login.html"
        ),
        name="login"
    ),

    path(
        "logout/",
        auth_views.LogoutView.as_view(),
        name="logout"
    ),

    path("tutores/", views.lista_tutores, name="lista_tutores"),

    path(
        "tutores/nuevo/",
        views.tutor_form,
        name="registrar_tutor"
    ),

    path(
        "tutores/<int:pk>/editar/",
        views.tutor_form,
        name="editar_tutor"
    ),

    path(
        "cuentas/nueva/",
        views.crear_cuenta,
        name="crear_cuenta"
    ),

    path(
        "casos/<int:pk>/historial/",
        views.historial_caso,
        name="historial_caso"
    ),

    path(
        "alertas/actualizar/",
        views.actualizar_alertas,
        name="actualizar_alertas"
    ),

    path(
        "<slug:slug>/",
        views.listado,
        name="modulo"
    ),

    path(
        "<slug:slug>/nuevo/",
        views.editar,
        name="crear_registro"
    ),

    path(
        "<slug:slug>/<int:pk>/",
        views.detalle,
        name="detalle_registro"
    ),

    path(
        "<slug:slug>/<int:pk>/editar/",
        views.editar,
        name="editar_registro"
    )
]
