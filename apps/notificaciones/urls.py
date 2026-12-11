from django.urls import path
from . import views

app_name = "notificaciones"

urlpatterns = [
    path("", views.bandeja, name="bandeja"),
    path("actualizar/", views.actualizar, name="actualizar"),
    path("<int:pk>/leer/", views.leer, name="leer"),
]