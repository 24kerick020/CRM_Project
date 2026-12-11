from django.urls import path, reverse_lazy
from django.contrib.auth import views as auth_views

from . import views

app_name = "usuarios"

urlpatterns = [

    path(
        "",
        views.listado,
        name="listado"
    ),

    path(
        "nuevo/",
        views.formulario,
        name="nuevo"
    ),

    path(
        "<int:pk>/editar/",
        views.formulario,
        name="editar"
    ),

    path(
        "roles/",
        views.roles,
        name="roles"
    ),

    path(
        "roles/restaurar/",
        views.restaurar_roles,
        name="restaurar_roles"
    ),

    path(
        "perfil/",
        views.perfil,
        name="perfil"
    ),

    path(
        "password/cambiar/",
        auth_views.PasswordChangeView.as_view(
            template_name="usuarios/cambiar_password.html",
            success_url=reverse_lazy("usuarios:perfil"),
        ),
        name="password_change"
    ),

    path(
        "password/recuperar/",
        auth_views.PasswordResetView.as_view(
            template_name="usuarios/password_reset_form.html",
            email_template_name="usuarios/password_reset_email.txt",
            subject_template_name="usuarios/password_reset_subject.txt",
            success_url=reverse_lazy("usuarios:password_reset_done"),
        ),
        name="password_reset"
    ),

    path(
        "password/enviado/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="usuarios/password_reset_done.html",
        ),
        name="password_reset_done"
    ),

    path(
        "password/restablecer/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="usuarios/password_reset_confirm.html",
            success_url=reverse_lazy("usuarios:password_reset_complete"),
        ),
        name="password_reset_confirm"
    ),

    path(
        "password/completo/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="usuarios/password_reset_complete.html",
        ),
        name="password_reset_complete"
    ),

]