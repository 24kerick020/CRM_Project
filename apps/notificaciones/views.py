from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from tutoria.views import context

from .services import (
    bandeja_autorizada,
    sincronizar_usuario,
)

@login_required
def bandeja(request):

    registros = bandeja_autorizada(request.user)

    pagina = Paginator(
        registros, 20
    ).get_page(request.GET.get("page"))

    return render(
        request,
        "notificaciones/bandeja.html",
        context(
            request,
            titulo="Mis notificaciones",
            pagina=pagina,
        )
    )

@login_required
@require_POST
def actualizar(request):

    sincronizar_usuario(request.user)

    return redirect("notificaciones:bandeja")

@login_required
@require_POST
def leer(request, pk):

    aviso = get_object_or_404(
        bandeja_autorizada(request.user),
        pk=pk,
    )

    aviso.leida = True

    aviso.save(update_fields=["leida"])

    return redirect("notificaciones:bandeja")