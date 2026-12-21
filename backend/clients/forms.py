from django import forms

from .models import Client


class ClientForm(forms.ModelForm):
    """
    Formulario para registrar y editar clientes en SmartInvoice.
    Utiliza el modelo Client para definir los campos.
    """

    class Meta:
        model = Client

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
        }