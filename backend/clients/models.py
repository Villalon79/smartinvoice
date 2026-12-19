
from django.db import models
from django.conf import settings


class Client(models.Model):
    """
    Representa un cliente asociado a una cuenta de usuario.
    El mismo cliente puede utilizarse en las distintas empresas
    que pertenezcan a ese usuario.
    """

    # Propietario de la cuenta a la que pertenece el cliente.
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="clients"
    )

    # Datos identificativos del cliente.
    name = models.CharField(max_length=150)
    tax_id = models.CharField(max_length=20)

    # Dirección fiscal.
    address = models.CharField(max_length=200)
    postal_code = models.CharField(max_length=10)
    city = models.CharField(max_length=100)
    province = models.CharField(max_length=100)
    country = models.CharField(max_length=100, default="España")

    # Datos de contacto: son opcionales.
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)

    # Fecha de creación del registro.
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
