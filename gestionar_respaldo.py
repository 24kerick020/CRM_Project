import argparse
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATABASE = BASE / "db.sqlite3"
RESPALDOS = BASE / "respaldos"

def verificar(ruta):

    if not ruta.is_file():
        raise RuntimeError("No existe el archivo de base de datos.")

    uri = ruta.resolve().as_uri() + "?mode=ro"

    with closing(sqlite3.connect(uri, uri=True)) as conexion:

        resultado = conexion.execute(
            "PRAGMA integrity_check"
        ).fetchall()

        if resultado != [("ok",)]:

            raise RuntimeError(
                "La base de datos presenta errores de integridad."
            )

        if conexion.execute(
            "PRAGMA foreign_key_check"
        ).fetchall():

            raise RuntimeError(
                "La base de datos contiene relaciones invalidas."
            )

        return set(
            conexion.execute(
                "SELECT app, name FROM django_migrations"
            ).fetchall()
        )

def copiar(origen, destino):

    uri = origen.resolve().as_uri() + "?mode=ro"

    with closing(sqlite3.connect(uri, uri=True)) as fuente:

        with closing(sqlite3.connect(destino)) as copia:

            fuente.backup(copia)

    verificar(destino)

def crear():

    verificar(DATABASE)

    RESPALDOS.mkdir(exist_ok=True, mode=0o700)

    fecha = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

    destino = RESPALDOS / f"crm_{fecha}.sqlite3"

    copiar(DATABASE, destino)

    print(f"Respaldo verificado: {destino}")

    return destino

def restaurar(archivo):

    origen = Path(archivo).resolve()

    if origen == DATABASE.resolve():
        raise RuntimeError("Seleccione un respaldo diferente.")

    migraciones = verificar(origen)

    actuales = verificar(DATABASE)

    if migraciones != actuales:

        raise RuntimeError(
            "El respaldo corresponde a otra version de migraciones."
        )

    respuesta = input(
        "Detenga Django y las tareas automaticas. Escriba RESTAURAR: "
    )

    if respuesta != "RESTAURAR":

        print("Operacion cancelada.")

        return

    crear()

    copiar(origen, DATABASE)

    print("Restauracion completada y verificada.")

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "accion",
        choices=["crear", "verificar", "restaurar"]
    )

    parser.add_argument("archivo", nargs="?")

    args = parser.parse_args()

    if args.accion == "crear":

        crear()

    elif args.accion == "verificar":

        if not args.archivo:
            parser.error("Indique un archivo.")

        verificar(Path(args.archivo))

        print("Integridad y relaciones correctas.")

    else:

        if not args.archivo:
            parser.error("Indique el respaldo.")

        restaurar(args.archivo)

if __name__ == "__main__":
    main()