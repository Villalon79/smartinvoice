
from django.db import models
from companies.models import Company
from clients.models import Client
from decimal import Decimal, ROUND_HALF_UP


class Invoice(models.Model):
    """
    Representa una factura emitida por una empresa
    a uno de sus clientes.
    """

    # Empresa que emite la factura.
    company = models.ForeignKey(
        Company,
        on_delete=models.PROTECT,
        related_name="invoices"
    )

    # Cliente al que se emite la factura.
    client = models.ForeignKey(
        Client,
        on_delete=models.PROTECT,
        related_name="invoices"
    )

    # Número identificativo de la factura.
    number = models.CharField(max_length=30)

    # Fechas de emisión y vencimiento.
    issue_date = models.DateField()
    due_date = models.DateField(blank=True, null=True)

    # Estado de la factura.
    STATUS_CHOICES = [
        ("draft", "Borrador"),
        ("issued", "Emitida"),
        ("paid", "Pagada"),
        ("cancelled", "Anulada"),
    ]

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="draft"
    )

    # Observaciones adicionales.
    notes = models.TextField(blank=True)

    # Fecha de creación del registro.
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Factura {self.number}"

    class Meta:
       """
       Define las reglas de integridad de las facturas.
       """

       constraints = [
          models.UniqueConstraint(
             fields=["company", "number"],
             name="unique_invoice_number_per_company"
         )
     ]

    @property
    def subtotal(self):
       """
       Calcula la base imponible de la factura.
       Suma los subtotales de todas sus líneas.
       """
       return sum(
          line.subtotal for line in self.lines.all()
       )

    @property
    def tax_total(self):
    #Calcula el IVA total de la factura.
    #Suma el IVA correspondiente a todas sus líneas.
       return sum(line.tax_amount for line in self.lines.all())

    @property
    def total(self):
    #Calcula el importe total de la factura.
    #Suma la base imponible y el IVA.
       return self.subtotal + self.tax_total
    

class InvoiceLine(models.Model):
    """
    Representa cada concepto incluido en una factura.
    Una factura puede contener varias líneas.
    """

    # Factura a la que pertenece este concepto.
    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.CASCADE,
        related_name="lines"
    )

    # Descripción del producto o servicio facturado.
    description = models.CharField(max_length=200)

    # Cantidad y precio unitario.
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    # Porcentaje de IVA aplicable a esta línea.
    tax_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=21.00
    )

    def __str__(self):
        return self.description

    @property
    def subtotal(self):
       """
       Calcula el importe de la línea antes de impuestos.
       Redondea el resultado a dos decimales.
       """
       importe = self.quantity * self.unit_price

       return importe.quantize(
          Decimal("0.01"),
          rounding=ROUND_HALF_UP
       )

    @property
    def tax_amount(self):
       """
       Calcula el IVA correspondiente a esta línea.
       Redondea el resultado a dos decimales.
       """
       importe = self.subtotal * self.tax_rate / Decimal("100")

       return importe.quantize(
           Decimal("0.01"),
           rounding=ROUND_HALF_UP
       )

    @property
    def total(self):
       """
       Calcula el importe total de la línea,
       sumando la base imponible y el IVA.
       """
       importe = self.subtotal + self.tax_amount

       return importe.quantize(
           Decimal("0.01"),
           rounding=ROUND_HALF_UP
       )

