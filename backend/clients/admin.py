

# Importamos el administrador de Django.
from django.contrib import admin

# Importamos el modelo Client.
from .models import Client


# Registramos Client en el panel de administración.
@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):

    # Columnas que aparecerán en el listado de clientes.
    list_display = (
        "name",       # Nombre del cliente.
        "tax_id",     # NIF o CIF.
        "company",    # Empresa a la que pertenece.
        "city",       # Ciudad.
        "email",      # Correo electrónico.
        "created_at", # Fecha de registro.
    )

    # Campos que se podrán utilizar para buscar clientes.
    search_fields = (
        "name",
        "tax_id",
        "email",
        "company__name",
    )

    # Filtros para organizar el listado.
    list_filter = (
        "company",
        "city",
        "province",
        "country",
    )
