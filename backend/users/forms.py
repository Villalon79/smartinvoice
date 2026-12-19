
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm


class OwnerRegistrationForm(UserCreationForm):
    """
    Formulario para registrar nuevos propietarios de SmartInvoice.
    Hereda de UserCreationForm para aprovechar las validaciones
    y el almacenamiento seguro de contraseñas de Django.
    """

    email = forms.EmailField(
        required=True,
        label="Correo electrónico"
    )

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "password1",
            "password2",
        ]

        labels = {
            "username": "Nombre de usuario",
        }

    def clean_email(self):
        """
        Comprueba que el correo electrónico no esté registrado
        previamente en otra cuenta.
        """
        email = self.cleaned_data["email"]

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "Este correo electrónico ya está registrado."
            )

        return email
