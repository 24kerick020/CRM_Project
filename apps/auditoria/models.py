from django.conf import settings
from django.db import models


class EventoAuditoria(models.Model):

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="eventos_auditoria"
    )

    entidad = models.CharField(max_length=100)
    registro = models.PositiveBigIntegerField(default=0)
    accion = models.CharField(max_length=40)
    cambios = models.JSONField(default=dict, blank=True)
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-fecha", "-pk"]

        indexes = [
            models.Index(fields=["entidad", "registro"]),
            models.Index(fields=["fecha"]),
        ]

        verbose_name = "evento de auditoria"
        verbose_name_plural = "eventos de auditoria"

    def __str__(self):
        return f"{self.entidad} - {self.accion}"