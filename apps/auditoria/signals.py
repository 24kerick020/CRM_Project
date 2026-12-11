from django.db.models.signals import (
    pre_save,
    post_save,
    post_delete,
    m2m_changed,
)

from django.contrib.auth.signals import (
    user_logged_in,
    user_logged_out,
)

from django.dispatch import receiver

from .models import EventoAuditoria
from .middleware import actor_actual


CAMPOS_CONTROL = {
    "estado",
    "condicion",
    "nivel_riesgo",
    "activo",
    "atendida",
    "cumplida",
    "fecha_fin",
    "responsable",
    "tutor",
}


def registrar(actor_id, entidad, registro, accion, cambios=None):

    if not actor_id:
        return

    EventoAuditoria.objects.create(
        actor_id=actor_id,
        entidad=entidad,
        registro=registro or 0,
        accion=accion,
        cambios=cambios or {},
    )


def autorizado(sender):

    return (
        sender._meta.app_label == "tutoria"
        and sender._meta.model_name != "historial"
        and not sender._meta.auto_created
    )


def normalizar(valor):

    if hasattr(valor, "isoformat"):
        return valor.isoformat()

    return valor


@receiver(pre_save)
def antes_de_guardar(
    sender, instance, raw=False, update_fields=None, **kwargs
):

    if raw or not actor_actual.get():
        return

    if not autorizado(sender):
        return

    campos = [
        campo.attname
        for campo in sender._meta.concrete_fields
        if campo.name in CAMPOS_CONTROL
        and (
            update_fields is None
            or campo.name in update_fields
            or campo.attname in update_fields
        )
    ]

    instance._campos_auditoria = campos

    instance._estado_anterior = (
        sender.objects.filter(pk=instance.pk)
        .values(*campos).first()
        if instance.pk and campos else {}
    ) or {}


@receiver(post_save)
def despues_de_guardar(sender, instance, created, raw=False, **kwargs):

    actor = actor_actual.get()

    if raw or not actor or not autorizado(sender):
        return

    cambios = {}

    anteriores = getattr(instance, "_estado_anterior", {})

    for campo in getattr(instance, "_campos_auditoria", []):

        anterior = normalizar(anteriores.get(campo))
        nuevo = normalizar(getattr(instance, campo))

        if anterior != nuevo:

            cambios[campo] = {
                "anterior": anterior,
                "nuevo": nuevo,
            }

    registrar(
        actor,
        sender._meta.label_lower,
        instance.pk,
        "CREAR" if created else "ACTUALIZAR",
        cambios,
    )


@receiver(post_delete)
def despues_de_eliminar(sender, instance, **kwargs):

    if autorizado(sender):

        registrar(
            actor_actual.get(),
            sender._meta.label_lower,
            instance.pk,
            "ELIMINAR",
        )


@receiver(m2m_changed)
def relacion_modificada(sender, instance, action, pk_set, **kwargs):

    if not actor_actual.get():
        return

    if not autorizado(instance.__class__):
        return

    if action not in ("post_add", "post_remove", "post_clear"):
        return

    registrar(
        actor_actual.get(),
        instance._meta.label_lower,
        instance.pk,
        "CAMBIO_RELACION",
        {
            "operacion": action,
            "cantidad": len(pk_set or []),
        },
    )


@receiver(user_logged_in)
def acceso_correcto(sender, request, user, **kwargs):

    registrar(
        user.pk,
        "auth.user",
        user.pk,
        "INICIAR_SESION",
    )


@receiver(user_logged_out)
def salida(sender, request, user, **kwargs):

    if user:

        registrar(
            user.pk,
            "auth.user",
            user.pk,
            "CERRAR_SESION",
        )