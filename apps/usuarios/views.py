from django.contrib import messages
from django.contrib.auth.models import User, Group
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.core.management import call_command
from django.db import transaction
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.views.decorators.http import require_POST

from rest_framework_simplejwt.token_blacklist.models import (
    OutstandingToken,
    BlacklistedToken,
)

from apps.auditoria.signals import registrar

from tutoria.views import context
from tutoria import models as m
from tutoria.management.commands.setup_tutor_roles import ROLES

from .forms import (
    UsuarioNuevoForm,
    UsuarioEditarForm,
    PerfilForm,
)


def exigir_admin(request):

    if not request.user.is_superuser:
        raise PermissionDenied


@login_required
def listado(request):

    exigir_admin(request)

    q = request.GET.get("q", "").strip()[:100]
    rol = request.GET.get("rol", "")
    estado = request.GET.get("estado", "")

    registros = User.objects.filter(
        is_superuser=False
    ).prefetch_related("groups").order_by("username")

    if q:

        registros = registros.filter(
            Q(username__icontains=q)
            | Q(first_name__icontains=q)
            | Q(last_name__icontains=q)
            | Q(email__icontains=q)
        )

    if rol in ROLES:
        registros = registros.filter(groups__name=rol)

    if estado in ("activo", "inactivo"):

        registros = registros.filter(
            is_active=(estado == "activo")
        )

    pagina = Paginator(
        registros.distinct(), 15
    ).get_page(request.GET.get("page"))

    return render(
        request,
        "usuarios/listado.html",
        context(
            request,
            titulo="Gestion de usuarios",
            pagina=pagina,
            q=q,
            rol=rol,
            estado=estado,
            roles_disponibles=list(ROLES),
        )
    )


@login_required
def formulario(request, pk=None):

    exigir_admin(request)

    cuenta = (
        get_object_or_404(User, pk=pk, is_superuser=False)
        if pk else None
    )

    anteriores = (
        list(cuenta.groups.values_list("name", flat=True))
        if cuenta else []
    )

    activo_anterior = cuenta.is_active if cuenta else None

    data = request.POST if request.method == "POST" else None

    form = (
        UsuarioEditarForm(data, instance=cuenta)
        if cuenta else UsuarioNuevoForm(data)
    )

    if request.method == "POST" and form.is_valid():

        rol = form.cleaned_data["role"]

        activo = form.cleaned_data.get("is_active", True)

        if cuenta:

            vinculado = m.Estudiante.objects.filter(
                usuario=cuenta
            ).exists()

            if vinculado and rol != "Estudiante":

                form.add_error(
                    "role",
                    "La cuenta esta vinculada a un estudiante."
                )

            asignaciones = m.AsignacionTutoria.objects.filter(
                tutor__usuario=cuenta,
                fecha_fin__isnull=True
            ).exists()

            casos = m.CasoSeguimiento.objects.filter(
                responsable=cuenta
            ).exclude(estado="CERRADO").exists()

            citas = m.CitaTutoria.objects.filter(
                tutor=cuenta,
                estado="PROGRAMADA"
            ).exists()

            if (
                asignaciones or casos or citas
            ) and (
                rol != "Tutor_Docente" or not activo
            ):

                form.add_error(
                    None,
                    "Reasigne o finalice las responsabilidades pendientes."
                )

            derivaciones = m.Derivacion.objects.filter(
                responsable=cuenta
            ).exclude(
                estado__in=["ATENDIDA", "CERRADA"]
            ).exists()

            if derivaciones and (
                rol != "Bienestar_Estudiantil" or not activo
            ):

                form.add_error(
                    None,
                    "Reasigne las derivaciones pendientes."
                )

        if not form.errors:

            with transaction.atomic():

                usuario = form.save(commit=False)

                usuario.is_staff = False
                usuario.is_superuser = False

                usuario.save()

                usuario.groups.set([
                    Group.objects.get(name=rol)
                ])

                usuario.user_permissions.clear()

                m.PerfilTutor.objects.get_or_create(
                    usuario=usuario
                )

                if not usuario.is_active:

                    for token in OutstandingToken.objects.filter(
                        user=usuario
                    ):

                        BlacklistedToken.objects.get_or_create(
                            token=token
                        )

                registrar(
                    request.user.pk,
                    "auth.user",
                    usuario.pk,
                    "ACTUALIZAR" if pk else "CREAR",
                    {
                        "roles_anteriores": anteriores,
                        "rol_nuevo": rol,
                        "activo_anterior": activo_anterior,
                        "activo_nuevo": usuario.is_active,
                    },
                )

            messages.success(
                request,
                "Cuenta institucional guardada correctamente."
            )

            return redirect("usuarios:listado")

    return render(
        request,
        "tutoria/formulario.html",
        context(
            request,
            titulo="Editar usuario" if pk else "Nuevo usuario",
            form=form,
            volver=reverse("usuarios:listado"),
        )
    )


@login_required
def roles(request):

    exigir_admin(request)

    grupos = Group.objects.filter(
        name__in=ROLES
    ).prefetch_related("permissions").order_by("name")

    return render(
        request,
        "usuarios/roles.html",
        context(
            request,
            titulo="Roles y permisos",
            grupos=grupos,
        )
    )


@login_required
@require_POST
def restaurar_roles(request):

    exigir_admin(request)

    with transaction.atomic():

        call_command("setup_tutor_roles")

        registrar(
            request.user.pk,
            "auth.group",
            0,
            "RESTAURAR_PERMISOS",
            {"roles": list(ROLES)},
        )

    messages.success(
        request,
        "Permisos institucionales restablecidos."
    )

    return redirect("usuarios:roles")


@login_required
def perfil(request):

    usuario = request.user

    perfil_obj = m.PerfilTutor.objects.filter(
        usuario=usuario
    ).first()

    form = PerfilForm(
        request.POST if request.method == "POST" else None,
        initial={
            "nombres": usuario.first_name,
            "apellidos": usuario.last_name,
            "telefono": (
                perfil_obj.telefono_institucional
                if perfil_obj else ""
            ),
        },
    )

    if request.method == "POST" and form.is_valid():

        with transaction.atomic():

            usuario.first_name = form.cleaned_data["nombres"]
            usuario.last_name = form.cleaned_data["apellidos"]

            usuario.save(
                update_fields=["first_name", "last_name"]
            )

            perfil_obj, _ = m.PerfilTutor.objects.get_or_create(
                usuario=usuario
            )

            perfil_obj.telefono_institucional = (
                form.cleaned_data["telefono"]
            )

            perfil_obj.save(
                update_fields=["telefono_institucional"]
            )

            registrar(
                usuario.pk,
                "auth.user",
                usuario.pk,
                "ACTUALIZAR_PERFIL",
            )

        messages.success(
            request,
            "Perfil actualizado correctamente."
        )

        return redirect("usuarios:perfil")

    return render(
        request,
        "usuarios/perfil.html",
        context(
            request,
            titulo="Mi perfil",
            form=form,
        )
    )