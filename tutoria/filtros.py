CAMPOS_FILTRABLES = (
    "estado",
    "condicion",
    "programa_estudios",
    "ciclo",
    "nivel_riesgo",
    "tipo_riesgo",
    "tipo",
    "modalidad",
    "activo",
    "atendida",
    "cumplida",
)

def aplicar_filtros(registros, modelo, parametros):

    filtros = []

    campos = {
        campo.name: campo
        for campo in modelo._meta.concrete_fields
    }

    for nombre in CAMPOS_FILTRABLES:

        if nombre not in campos:
            continue

        campo = campos[nombre]

        if campo.choices:

            opciones = [
                (str(valor), etiqueta)
                for valor, etiqueta in campo.flatchoices
            ]

        elif campo.get_internal_type() == "BooleanField":

            opciones = [
                ("1", "Si"),
                ("0", "No"),
            ]

        elif nombre == "ciclo":

            opciones = [
                (str(numero), f"Ciclo {numero}")
                for numero in range(1, 7)
            ]

        else:

            continue

        seleccionado = parametros.get("f_" + nombre, "")

        if seleccionado in [valor for valor, _ in opciones]:

            valor = seleccionado

            if campo.get_internal_type() == "BooleanField":
                valor = seleccionado == "1"

            registros = registros.filter(**{nombre: valor})

        filtros.append({
            "nombre": "f_" + nombre,
            "etiqueta": str(campo.verbose_name).capitalize(),
            "opciones": opciones,
            "seleccionado": seleccionado,
        })

    return registros, filtros