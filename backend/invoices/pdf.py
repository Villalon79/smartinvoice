
from io import BytesIO
from decimal import Decimal

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
   # Permite insertar imágenes dentro del documento PDF. 
    Image,
)


def generar_factura_pdf(invoice):

    """
    Genera el PDF de una factura utilizando sus datos
    y devuelve el documento preparado en memoria.
    """

    # Crear un archivo temporal en memoria para el PDF.
    buffer = BytesIO()

    # Configurar el documento en formato A4.
    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
    )

    # Obtener los estilos de texto.
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "InvoiceTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        textColor=colors.HexColor("#24476B"),
    )

    right_style = ParagraphStyle(
        "Right",
        parent=styles["Normal"],
        alignment=TA_RIGHT,
    )

    # Lista de elementos que formarán el PDF.
    elements = []

        # Preparamos la cabecera de la factura.
    # Obtenemos la empresa emisora de esta factura.
    company = invoice.company

    # Creamos una celda vacía para cuando no exista logotipo.
    logo_element = ""

    # Comprobamos si la empresa tiene un logotipo guardado.
    if company.logo:

        # Abrimos la imagen desde el almacenamiento de Django.
        logo_element = Image(
            company.logo.path,
            width=35 * mm,
            height=25 * mm,
        )

        # Evitamos deformar el logotipo al ajustar sus dimensiones.
        logo_element.hAlign = "LEFT"

    # Creamos una tabla para colocar el logotipo a la izquierda
    # y el título FACTURA a la derecha.
    header_table = Table(
        [[
            logo_element,
            Paragraph("FACTURA", title_style),
        ]],
        colWidths=[75 * mm, 90 * mm],
    )

    # Alineamos verticalmente los elementos de la cabecera.
    header_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (0, 0), "LEFT"),
        ("ALIGN", (1, 0), (1, 0), "RIGHT"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ]))

    # Añadimos la cabecera al documento PDF.
    elements.append(header_table)
    elements.append(Spacer(1, 10 * mm))


    elements.append(Paragraph(
        f"<b>{company.name}</b>",
        styles["Normal"]
    ))

    elements.append(Paragraph(
        f"NIF/CIF: {company.tax_id}<br/>"
        f"{company.address}<br/>"
        f"{company.postal_code} {company.city}<br/>"
        f"{company.province}, {company.country}",
        styles["Normal"]
    ))

    elements.append(Spacer(1, 8 * mm))

    # Datos históricos del cliente guardados en la factura.
    client = invoice.client_data or {}

    elements.append(Paragraph("<b>DATOS DEL CLIENTE</b>", styles["Heading2"]))

    elements.append(Paragraph(
        f"{client.get('name', invoice.client.name)}<br/>"
        f"NIF/CIF: {client.get('tax_id', '')}<br/>"
        f"{client.get('address', '')}<br/>"
        f"{client.get('postal_code', '')} "
        f"{client.get('city', '')}<br/>"
        f"{client.get('province', '')}, "
        f"{client.get('country', '')}",
        styles["Normal"]
    ))

    elements.append(Spacer(1, 8 * mm))

    # Número y fechas de la factura.
    elements.append(Paragraph(
        f"<b>Número de factura:</b> {invoice.number}",
        styles["Normal"]
    ))

    elements.append(Paragraph(
        f"<b>Fecha de emisión:</b> {invoice.issue_date.strftime('%d/%m/%Y')}",
        styles["Normal"]
    ))

    if invoice.due_date:
        elements.append(Paragraph(
            f"<b>Fecha de vencimiento:</b> "
            f"{invoice.due_date.strftime('%d/%m/%Y')}",
            styles["Normal"]
        ))

    elements.append(Spacer(1, 8 * mm))

    # Tabla con los conceptos de la factura.
    table_data = [
        ["Concepto", "Cantidad", "Precio unitario", "Importe"]
    ]

    for line in invoice.lines.all():
        quantity = (
            line.quantity
            if line.quantity is not None
            else Decimal("1")
        )

                # Mostramos la cantidad solo cuando es distinta de uno.
        quantity_display = (
            "" if quantity == Decimal("1") else str(quantity)
        )

        # Añadimos los datos de la línea a la tabla del PDF.
        table_data.append([
            Paragraph(line.description, styles["Normal"]),
            quantity_display,
            f"{line.unit_price:.2f} €",
            f"{line.subtotal:.2f} €",
        ])

    concepts_table = Table(
        table_data,
        colWidths=[85 * mm, 20 * mm, 30 * mm, 30 * mm],
    )

    concepts_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#24476B")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
        ("PADDING", (0, 0), (-1, -1), 7),
    ]))

    elements.append(concepts_table)
    elements.append(Spacer(1, 8 * mm))

    # Resumen económico de la factura.
    totals_data = [
        ["Base imponible:", f"{invoice.subtotal:.2f} €"],
        [f"IVA ({invoice.tax_rate}%):", f"{invoice.tax_total:.2f} €"],
        ["TOTAL:", f"{invoice.total:.2f} €"],
    ]

    totals_table = Table(
        totals_data,
        colWidths=[140 * mm, 25 * mm],
        hAlign="RIGHT",
    )

    totals_table.setStyle(TableStyle([
        ("ALIGN", (1, 0), (1, -1), "RIGHT"),
        ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
        ("LINEABOVE", (0, -1), (-1, -1), 1, colors.black),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))

    elements.append(totals_table)
    elements.append(Spacer(1, 8 * mm))

    # Forma de pago y datos bancarios históricos.
    elements.append(Paragraph(
        f"<b>Forma de pago:</b> {invoice.get_payment_method_display()}",
        styles["Normal"]
    ))

        # Insertar el sello de la empresa si existe.
    if company.stamp:

        # Abrimos la imagen del sello desde el almacenamiento de Django.
        stamp_element = Image(
            company.stamp.path,
            width=35 * mm,
            height=25 * mm,
        )

        # Centramos horizontalmente el sello en el PDF.
        stamp_element.hAlign = "CENTER"

        # Añadimos un pequeño espacio antes del sello.
        elements.append(Spacer(1, 5 * mm))

        # Incorporamos el sello al contenido del PDF.
        elements.append(stamp_element)

    if invoice.payment_method == "transfer" and invoice.bank_details:
        elements.append(Paragraph(
            f"<b>Datos bancarios:</b><br/>{invoice.bank_details}",
            styles["Normal"]
        ))

    # Observaciones, si existen.

    if invoice.notes:
        elements.append(Spacer(1, 5 * mm))
        elements.append(Paragraph(
            "<b>Observaciones:</b>",
            styles["Normal"]
        ))
        elements.append(Paragraph(
            invoice.notes,
            styles["Normal"]
        ))

    # Construir el documento PDF.
    document.build(elements)

    # Volver al principio del archivo en memoria.
    buffer.seek(0)

    return buffer
