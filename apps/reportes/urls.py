from django.urls import path

from . import views

from . import codigos_qr


app_name = "reportes"


urlpatterns = [

    path(
        "",
        views.centro,
        name="centro"
    ),

    path(
        "resumen/<str:formato>/",
        views.exportar_resumen,
        name="resumen"
    ),

    path(
        "casos/<str:formato>/",
        views.exportar_casos,
        name="casos"
    ),

    path(
        "qr/caso/<int:pk>/",
        codigos_qr.qr_caso,
        name="qr_caso"
    ),

]