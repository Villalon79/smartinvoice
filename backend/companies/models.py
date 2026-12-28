

from django.conf import settings
from django.db import models


class Company(models.Model):
    # Usuario propietario de la empresa
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="companies"
    )

    # Datos fiscales
    name = models.CharField(max_length=150)
    tax_id = models.CharField(max_length=20, unique=True)
    address = models.CharField(max_length=200)
    postal_code = models.CharField(max_length=10)
    city = models.CharField(max_length=100)
    province = models.CharField(max_length=100)
    country = models.CharField(max_length=100, default="España")

    # Datos de contacto
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)

    # Imagen del logotipo de la empresa.
    # Django guardará el archivo dentro de companies/logos/.
    logo = models.ImageField(
        upload_to="companies/logos/",
        blank=True,
        null=True
    )

    # Imagen del sello de la empresa.
    # Django guardará el archivo dentro de companies/stamps/.
    stamp = models.ImageField(
        upload_to="companies/stamps/",
        blank=True,
        null=True
    )

    # Datos bancarios de la empresa para recibir transferencias.
    bank_account_holder = models.CharField(
        max_length=150,
        blank=True
    )

    iban = models.CharField(
        max_length=34,
        blank=True
    )
    # Fecha de creación
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
