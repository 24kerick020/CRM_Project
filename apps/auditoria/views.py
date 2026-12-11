from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.shortcuts import render

from tutoria.views import context
from .models import EventoAuditoria


@login_required
def listado(request):

    if not request.user.is_superuser:
        raise PermissionDenied

    q = request.GET.get("q", "").strip()[:100]

    registros = EventoAuditoria.objects.select_related(
        "actor"
    )

    if q:
        registros = registros.filter(entidad__icontains=q)

    pagina = Paginator(
        registros, 25
    ).get_page(request.GET.get("page"))

    return render(
        request,
        "auditoria/listado.html",
        context(
            request,
            titulo="Auditoria institucional",
            pagina=pagina,
            q=q,
        )
    )