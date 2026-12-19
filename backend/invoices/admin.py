

# Importamos el administrador de Django.
from django.contrib import admin

# Importamos los modelos de facturas y sus conceptos.
from .models import Invoice, InvoiceLine


# Permite añadir y gestionar los conceptos
# directamente dentro del formulario de una factura.
class InvoiceLineInline(admin.TabularInline):
    model = InvoiceLine
    extra = 1


# Configuramos la administración de facturas.
@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):

    # Columnas que aparecerán en el listado.
    list_display = (
        "number",
        "company",
        "client",
        "issue_date",
        "status",
    )

    # Campos que permitirán buscar facturas.
    search_fields = (
        "number",
        "company__name",
        "client__name",
    )

    # Filtros para facilitar la consulta.
    list_filter = (
        "status",
        "issue_date",
        "company",
    )

    # Mostramos los conceptos dentro de la propia factura.
    inlines = [InvoiceLineInline]
