from rest_framework import viewsets, filters

from rest_framework.permissions import IsAuthenticated
from rest_framework.throttling import ScopedRateThrottle

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenBlacklistView,
)

from tutoria import models as m
from tutoria.access import scope

from . import serializers as s
from .permissions import PermisoConsultaCRM


class ObtenerToken(TokenObtainPairView):

    throttle_classes = [ScopedRateThrottle]

    throttle_scope = "token"


class RenovarToken(TokenRefreshView):

    throttle_classes = [ScopedRateThrottle]

    throttle_scope = "token"


class RevocarToken(TokenBlacklistView):

    throttle_classes = [ScopedRateThrottle]

    throttle_scope = "token"


class ConsultaCRM(viewsets.ReadOnlyModelViewSet):

    permission_classes = [
        IsAuthenticated,
        PermisoConsultaCRM,
    ]

    model = None

    filter_backends = [
        filters.OrderingFilter,
    ]

    ordering_fields = ["id"]

    ordering = ["id"]

    def get_queryset(self):

        return scope(
            self.request.user,
            self.model
        ).order_by("pk")


class EstudianteViewSet(ConsultaCRM):

    model = m.Estudiante

    serializer_class = s.EstudianteSerializer

    filter_backends = [
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    search_fields = [
        "nombre",
        "apellido",
        "programa_estudios",
    ]

    ordering_fields = [
        "id",
        "nombre",
        "apellido",
        "ciclo",
    ]


class TutorViewSet(ConsultaCRM):

    model = m.PerfilTutor

    serializer_class = s.TutorSerializer

    def get_queryset(self):

        return super().get_queryset().select_related(
            "usuario"
        )


class AsignacionViewSet(ConsultaCRM):

    model = m.AsignacionTutoria

    serializer_class = s.AsignacionSerializer


class CasoViewSet(ConsultaCRM):

    model = m.CasoSeguimiento

    serializer_class = s.CasoSerializer


class SolicitudViewSet(ConsultaCRM):

    model = m.SolicitudTutoria

    serializer_class = s.SolicitudSerializer


class CitaViewSet(ConsultaCRM):

    model = m.CitaTutoria

    serializer_class = s.CitaSerializer


class SesionViewSet(ConsultaCRM):

    model = m.SesionTutoria

    serializer_class = s.SesionSerializer


class CompromisoViewSet(ConsultaCRM):

    model = m.Compromiso

    serializer_class = s.CompromisoSerializer


class DerivacionViewSet(ConsultaCRM):

    model = m.Derivacion

    serializer_class = s.DerivacionSerializer


class PermanenciaViewSet(ConsultaCRM):

    model = m.Permanencia

    serializer_class = s.PermanenciaSerializer