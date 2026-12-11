from django.contrib.auth.decorators import login_required

from django.shortcuts import render

from django.http import HttpResponse, HttpResponseBadRequest

from django.views.decorators.http import require_GET

from django.utils.cache import add_never_cache_headers

from tutoria.views import context

from .forms import ReporteCasosForm

from .services import (
    ENCABEZADOS,
    verificar_permiso,
    obtener_casos,
    convertir_filas,
    indicadores
)

from .exportadores import (
    generar_pdf,
    generar_excel
)


def descargar(formato, titulo, encabezados, filas):

    if formato == "pdf":

        contenido = generar_pdf(
            titulo,
            encabezados,
            filas
        )

        respuesta = HttpResponse(

            contenido,

            content_type="application/pdf"

        )

        nombre = "Reporte_Tutoria.pdf"

    elif formato == "excel":

        contenido = generar_excel(
            titulo,
            encabezados,
            filas
        )

        respuesta = HttpResponse(

            contenido,

            content_type=(
                "application/vnd.openxmlformats-"
                "officedocument.spreadsheetml.sheet"
            )

        )

        nombre = "Reporte_Tutoria.xlsx"

    else:

        return HttpResponseBadRequest(
            "Formato no autorizado."
        )

    respuesta["Content-Disposition"] = (
        f'attachment; filename="{nombre}"'
    )

    add_never_cache_headers(respuesta)

    return respuesta


@login_required
@require_GET
def centro(request):

    verificar_permiso(request.user)

    formulario = ReporteCasosForm(request.GET)

    filas = []

    total = 0

    if formulario.is_valid():

        casos = obtener_casos(
            request.user,
            formulario.cleaned_data
        )

        total = casos.count()

        filas = convertir_filas(
            casos[:50]
        )

    respuesta = render(

        request,

        "reportes/centro.html",

        context(

            request,

            titulo="Centro de reportes",

            form=formulario,

            filas=filas,

            total=total,

            encabezados=ENCABEZADOS,

            indicadores=indicadores(
                request.user
            )

        )

    )

    add_never_cache_headers(respuesta)

    return respuesta


@login_required
@require_GET
def exportar_casos(request, formato):

    verificar_permiso(request.user)

    formulario = ReporteCasosForm(request.GET)

    if not formulario.is_valid():

        return HttpResponseBadRequest(
            "Los filtros no son válidos."
        )

    casos = obtener_casos(
        request.user,
        formulario.cleaned_data
    )

    registros = list(casos[:5001])

    if len(registros) > 5000:

        return HttpResponseBadRequest(
            "Seleccione un filtro más específico."
        )

    return descargar(

        formato,

        "Reporte de casos de seguimiento",

        ENCABEZADOS,

        convertir_filas(registros)

    )


@login_required
@require_GET
def exportar_resumen(request, formato):

    verificar_permiso(request.user)

    return descargar(

        formato,

        "Resumen institucional de tutoría",

        ["Indicador", "Cantidad"],

        indicadores(request.user)

    )