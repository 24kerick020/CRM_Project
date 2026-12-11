from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import PerfilTutor


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def crear_perfil_tutor(sender, instance, created, **kwargs):
    if created:
        PerfilTutor.objects.get_or_create(usuario=instance)
