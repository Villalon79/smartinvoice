
from django import forms
from django.forms import inlineformset_factory

from .models import Invoice, InvoiceLine
from clients.models import Client


class InvoiceForm(forms.ModelForm):
    """
    Formulario para crear y editar facturas en SmartInvoice.
    """

    class Meta:
        model = Invoice

        # La empresa se asignará automáticamente desde la URL.
        fields = [
           "client",
           "number",
           "issue_date",
           "tax_rate",
           "due_date",
           "status",
           "notes",
           "payment_method",
           "bank_details",
        ]

        labels = {
            "client": "Cliente",
            "number": "Número de factura",
            "issue_date": "Fecha de emisión",
            "due_date": "Fecha de vencimiento",
            "status": "Estado de la factura",
            "notes": "Observaciones",
            "payment_method": "Forma de pago",
            "bank_details": "Datos bancarios para el ingreso",
            "tax_rate": "IVA (%)",
        }

        widgets = {
            "issue_date": forms.DateInput(
                attrs={"type": "date"}
            ),
            "due_date": forms.DateInput(
                attrs={"type": "date"}
            ),
            "notes": forms.Textarea(
                attrs={"rows": 4}
            ),
            "bank_details": forms.Textarea(
                attrs={
                    "rows": 3,
                    "placeholder": "Titular de la cuenta e IBAN...",
                }
            ),
            "tax_rate": forms.NumberInput(
               attrs={
                  "step": "0.01",
                  "min": "0",
                  "max": "100",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        """
        Filtra los clientes asociados al propietario autenticado.
        """

        owner = kwargs.pop("owner", None)

        super().__init__(*args, **kwargs)

        if owner is not None:
            self.fields["client"].queryset = Client.objects.filter(
                owner=owner
            )


class InvoiceLineForm(forms.ModelForm):
    """
    Formulario para introducir cada concepto de una factura.
    Permite utilizar descripciones extensas.
    """

    class Meta:
        model = InvoiceLine

        # Estos campos pertenecen a cada concepto de factura.
        fields = [
            "description",
            "quantity",
            "unit_price",
        ]

        labels = {
            "description": "Concepto",
            "quantity": "Cantidad",
            "unit_price": "Precio unitario (€)",
        }

        widgets = {
            "description": forms.Textarea(
                attrs={
                    "rows": 4,
                    "placeholder": "Describe el producto o servicio...",
                }
            ),
        }


# Permite añadir varios conceptos a una misma factura.
# No se establece un número máximo de líneas.
InvoiceLineFormSet = inlineformset_factory(
    Invoice,
    InvoiceLine,
    form=InvoiceLineForm,
    extra=1,
    can_delete=True,
)
