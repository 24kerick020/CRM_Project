from .services import bandeja_autorizada

def contador(request):

    cantidad = 0

    if request.user.is_authenticated:

        cantidad = bandeja_autorizada(
            request.user
        ).filter(leida=False).count()

    return {
        "crm_notificaciones": cantidad,
    }