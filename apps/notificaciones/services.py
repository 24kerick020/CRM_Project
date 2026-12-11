from datetime import timedelta

from django.utils import timezone
from django.db import transaction

from tutoria import models as m
from tutoria.access import allowed, scope

from .models import Notificacion

def avisos_autorizados(usuario):

    avisos = {}

    hoy = timezone.localdate()
    ahora = timezone.now()

    configuracion = [

        (
            m.Compromiso,
            "compromiso",
            "Compromiso pendiente",
            "Existe un compromiso que requiere seguimiento.",
            {
                "estado": "PENDIENTE",
                "fecha_limite__lte": hoy,
            },
        ),

        (
            m.FactorRiesgo,
            "factor",
            "Factor de riesgo activo",
            "Existe un factor de riesgo registrado.",
            {"activo": True},
        ),

        (
            m.CitaTutoria,
            "cita",
            "Proxima cita tutorial",
            "Existe una cita programada en las proximas 24 horas.",
            {
                "estado": "PROGRAMADA",
                "inicio__gte": ahora,
                "inicio__lte": ahora + timedelta(hours=24),
            },
        ),

        (
            m.Derivacion,
            "derivacion",
            "Derivacion pendiente",
            "Existe una derivacion pendiente de atencion.",
            {"estado": "PENDIENTE"},
        ),

    ]

    if not usuario.is_active:
        return avisos

    for modelo, tipo, titulo, mensaje, filtros in configuracion:

        if not allowed(usuario, modelo, "view"):
            continue

        registros = scope(usuario, modelo).filter(**filtros)

        if modelo is m.Compromiso:

            registros = registros.exclude(
                caso__estado="CERRADO"
            )

        for pk in registros.values_list("pk", flat=True):

            avisos[f"auto:{tipo}:{pk}"] = (
                titulo,
                mensaje,
            )

    return avisos

@transaction.atomic
def sincronizar_usuario(usuario):

    avisos = avisos_autorizados(usuario)

    cantidad = 0

    for clave, (titulo, mensaje) in avisos.items():

        aviso, creado = Notificacion.objects.get_or_create(
            destinatario=usuario,
            clave=clave,
            defaults={
                "titulo": titulo,
                "mensaje": mensaje,
            },
        )

        if creado:

            cantidad += 1

        elif not aviso.vigente:

            aviso.vigente = True
            aviso.leida = False

            aviso.save(
                update_fields=["vigente", "leida"]
            )

    Notificacion.objects.filter(
        destinatario=usuario,
        vigente=True,
    ).exclude(
        clave__in=avisos.keys()
    ).update(vigente=False)

    return cantidad

def bandeja_autorizada(usuario):

    claves = list(avisos_autorizados(usuario))

    return Notificacion.objects.filter(
        destinatario=usuario,
        vigente=True,
        clave__in=claves,
    )