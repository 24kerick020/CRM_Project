import os
import sys
import django


os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "tutor360_project.settings"
)

django.setup()

from django.contrib.auth.models import Group, User
from django.db import connection
from tutoria.management.commands.setup_tutor_roles import ROLES
from tutoria.models import Estudiante, CasoSeguimiento, SesionTutoria


resultados = []


def check(descripcion, correcto):

    resultados.append(bool(correcto))

    estado = "OK" if correcto else "FALLO"

    print(f"[{estado}] {descripcion}")


print("CRM TUTORIA Y ACOMPANAMIENTO ESTUDIANTIL")

print("\n== BASE DE DATOS ==")

with connection.cursor() as cursor:

    cursor.execute("PRAGMA integrity_check")
    check("Integridad de SQLite", cursor.fetchone()[0] == "ok")

    cursor.execute("PRAGMA foreign_key_check")
    check("Integridad de relaciones", not cursor.fetchall())


print("\n== DATOS SEMBRADOS ==")

for modelo, minimo in (
    (Estudiante, 10),
    (CasoSeguimiento, 15),
    (SesionTutoria, 20)
):

    cantidad = modelo.objects.count()

    check(
        f"{modelo.__name__}: {cantidad} registros, mínimo {minimo}",
        cantidad >= minimo
    )


print("\n== ROLES Y PERMISOS ==")

for nombre, modelos in ROLES.items():

    grupo = Group.objects.filter(name=nombre).first()

    if grupo is None:
        check(f"Existe grupo {nombre}", False)
        continue

    esperados = {
        f"{accion}_{modelo._meta.model_name}"
        for modelo, acciones in modelos.items()
        for accion in acciones
    }

    actuales = set(
        grupo.permissions.filter(
            content_type__app_label="tutoria"
        ).values_list("codename", flat=True)
    )

    check(
        f"Permisos correctos para {nombre}",
        esperados == actuales
    )

    check(
        f"Usuario activo para {nombre}",
        grupo.user_set.filter(is_active=True).exists()
    )


print("\n== PERFILES ==")

check(
    "Todos los usuarios tienen perfil",
    not User.objects.filter(perfil_tutor__isnull=True).exists()
)


print("\n== RESULTADO FINAL ==")

print(f"{sum(resultados)}/{len(resultados)} comprobaciones correctas.")

if all(resultados):
    print("VERIFICACION EXITOSA")
    sys.exit(0)

print("VERIFICACION CON FALLOS")
sys.exit(1)
