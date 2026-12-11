from io import BytesIO

import qrcode

from django.contrib.auth.decorators import login_required

from django.core.exceptions import PermissionDenied

from django.shortcuts import get_object_or_404

from django.urls import reverse

from django.http import HttpResponse

from django.views.decorators.http import require_GET

from django.utils.cache import add_never_cache_headers

from tutoria.models import CasoSeguimiento

from tutoria.access import allowed, scope


@login_required
@require_GET
def qr_caso(request, pk):

    usuario = request.user

    if not allowed(
        usuario,
        CasoSeguimiento,
        "view"
    ):

        raise PermissionDenied

    caso = get_object_or_404(

        scope(
            usuario,
            CasoSeguimiento
        ),

        pk=pk

    )

    ruta = reverse(
        "historial_caso",
        args=[caso.pk]
    )

    direccion = request.build_absolute_uri(
        ruta
    )

    codigo = qrcode.QRCode(

        version=None,

        error_correction=(
            qrcode.constants.ERROR_CORRECT_M
        ),

        box_size=10,

        border=4,

    )

    codigo.add_data(direccion)

    codigo.make(fit=True)

    imagen = codigo.make_image(

        fill_color="black",

        back_color="white"

    )

    buffer = BytesIO()

    imagen.save(
        buffer,
        format="PNG"
    )

    respuesta = HttpResponse(

        buffer.getvalue(),

        content_type="image/png"

    )

    respuesta["Content-Disposition"] = (

        f'inline; filename="Caso_{caso.pk}_QR.png"'

    )

    add_never_cache_headers(respuesta)

    return respuesta