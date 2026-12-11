from io import BytesIO

from django.utils import timezone

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

from openpyxl import Workbook
from openpyxl.styles import (
    Font,
    PatternFill,
    Alignment
)

from openpyxl.utils import get_column_letter


AZUL = "#102747"
FONDO = "#F4F7FB"


def generar_pdf(titulo, encabezados, filas):

    buffer = BytesIO()

    documento = SimpleDocTemplate(

        buffer,

        pagesize=landscape(A4),

        rightMargin=30,

        leftMargin=30,

        topMargin=35,

        bottomMargin=35,

        title=titulo,

    )

    estilos = getSampleStyleSheet()

    estilos["Title"].textColor = colors.HexColor(
        AZUL
    )

    elementos = [

        Paragraph(
            "IES Público Chancay",
            estilos["Title"]
        ),

        Paragraph(
            "CRM Tutoría y Acompañamiento Estudiantil",
            estilos["Heading2"]
        ),

        Paragraph(
            titulo,
            estilos["Heading3"]
        ),

        Paragraph(
            f"Fecha de emisión: "
            f"{timezone.localdate():%d/%m/%Y}",
            estilos["Normal"]
        ),

        Paragraph(
            f"Total de registros: {len(filas)}",
            estilos["Normal"]
        ),

        Spacer(1, 18),

    ]

    datos = [encabezados] + filas

    if not filas:

        datos.append(
            ["Sin registros"] +
            [""] * (len(encabezados) - 1)
        )

    ancho = (
        landscape(A4)[0] - 75
    ) / len(encabezados)

    tabla = Table(

        datos,

        colWidths=[
            ancho
        ] * len(encabezados),

        repeatRows=1,

    )

    tabla.setStyle(TableStyle([

        (
            "BACKGROUND",
            (0, 0),
            (-1, 0),
            colors.HexColor(AZUL)
        ),

        (
            "TEXTCOLOR",
            (0, 0),
            (-1, 0),
            colors.white
        ),

        (
            "FONTNAME",
            (0, 0),
            (-1, 0),
            "Helvetica-Bold"
        ),

        (
            "FONTSIZE",
            (0, 0),
            (-1, -1),
            9
        ),

        (
            "GRID",
            (0, 0),
            (-1, -1),
            0.4,
            colors.lightgrey
        ),

        (
            "ROWBACKGROUNDS",
            (0, 1),
            (-1, -1),
            [
                colors.white,
                colors.HexColor(FONDO)
            ]
        ),

        (
            "BOTTOMPADDING",
            (0, 0),
            (-1, -1),
            9
        ),

        (
            "TOPPADDING",
            (0, 0),
            (-1, -1),
            9
        ),

    ]))

    elementos.append(tabla)

    documento.build(elementos)

    return buffer.getvalue()


def generar_excel(titulo, encabezados, filas):

    libro = Workbook()

    hoja = libro.active

    hoja.title = "Reporte CRM"

    ultima = get_column_letter(
        len(encabezados)
    )

    hoja.merge_cells(f"A1:{ultima}1")

    hoja["A1"] = (
        "CRM Tutoría y Acompañamiento Estudiantil"
    )

    hoja["A1"].font = Font(
        bold=True,
        size=15,
        color="102747"
    )

    hoja.merge_cells(f"A2:{ultima}2")

    hoja["A2"] = titulo

    hoja["A2"].font = Font(
        bold=True,
        size=12
    )

    hoja.append([

        "Fecha de emisión",

        timezone.localdate().isoformat(),

    ])

    hoja.append([])

    hoja.append(encabezados)

    for celda in hoja[5]:

        celda.fill = PatternFill(
            "solid",
            fgColor="173557"
        )

        celda.font = Font(
            bold=True,
            color="FFFFFF"
        )

        celda.alignment = Alignment(
            horizontal="center"
        )

    for numero, fila in enumerate(filas, start=6):

        hoja.append(fila)

        if numero % 2 == 0:

            for celda in hoja[numero]:

                celda.fill = PatternFill(
                    "solid",
                    fgColor="F4F7FB"
                )

    for indice in range(
        1, len(encabezados) + 1
    ):

        hoja.column_dimensions[
            get_column_letter(indice)
        ].width = 27

    if len(encabezados) == 2:

        hoja.column_dimensions["A"].width = 52

    hoja.freeze_panes = "A6"

    hoja.auto_filter.ref = (
        f"A5:{ultima}{hoja.max_row}"
    )

    buffer = BytesIO()

    libro.save(buffer)

    return buffer.getvalue()