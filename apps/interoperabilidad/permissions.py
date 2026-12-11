from rest_framework.permissions import BasePermission

from tutoria.access import allowed


class PermisoConsultaCRM(BasePermission):

    message = "No tiene permiso para consultar este recurso."

    def has_permission(self, request, view):

        usuario = request.user

        if not usuario.is_authenticated:
            return False

        if not usuario.is_active:
            return False

        modelo = getattr(view, "model", None)

        if modelo is None:
            return False

        return allowed(
            usuario,
            modelo,
            "view"
        )