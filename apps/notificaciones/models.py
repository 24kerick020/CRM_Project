from django.conf import settings
from django.db import models

class Notificacion(models.Model):

    destinatario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="avisos_crm",
    )

    clave = models.CharField(max_length=100)
    titulo = models.CharField(max_length=150)
    mensaje = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)

    leida = models.BooleanField(default=False)
    vigente = models.BooleanField(default=True)

    class Meta:

        ordering = ["-fecha", "-pk"]

        constraints = [
            models.UniqueConstraint(
                fields=["destinatario", "clave"],
                name="aviso_crm_destinatario_clave",
            )
        ]

        indexes = [
            models.Index(
                fields=["destinatario", "vigente", "leida"]
            )
        ]

    def __str__(self):
        return self.titulo