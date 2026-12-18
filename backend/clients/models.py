
from django.db import models
from companies.models import Company


class Client(models.Model):
    """
    Representa un cliente de una empresa.
    Cada cliente pertenece a una empresa concreta para
    mantener separados los datos de las distintas empresas.
    """

    # Empresa a la que pertenece este cliente.
    # PROTECT evita eliminar una empresa si todavía tiene clientes.
    company = models.ForeignKey(
        Company,
        on_delete=models.PROTECT,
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

