
from django import forms

from .models import Company


class CompanyForm(forms.ModelForm):
    """
    Formulario para registrar y editar empresas en SmartInvoice.
    Utiliza el modelo Company para definir los campos.
    """

    class Meta:
        model = Company

        # El propietario se asignará automáticamente desde la sesión.
        # No debe poder seleccionarse desde el formulario.
        fields = [
            "name",
            "tax_id",
            "address",
            "postal_code",
            "city",
            "province",
            "country",
            "email",
            "phone",
            "bank_account_holder",
            "iban",
        ]

        labels = {
            "name": "Nombre o razón social",
            "tax_id": "NIF/CIF",
            "address": "Dirección fiscal",
            "postal_code": "Código postal",
            "city": "Localidad",
            "province": "Provincia",
            "country": "País",
            "email": "Correo electrónico",
            "phone": "Teléfono",
            "bank_account_holder": "Titular de la cuenta bancaria",
            "iban": "IBAN",
        }
