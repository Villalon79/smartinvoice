
from django.contrib import admin
from .models import Client


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):

    # Datos que aparecerán en el listado de clientes.
    list_display = (
        "name",
        "tax_id",
        "owner",
        "city",
        "email",
        "created_at",
    )

    # Campos que se podrán utilizar para buscar clientes.
    search_fields = (
        "name",
        "tax_id",
        "email",
        "owner__username",
    )

    # Filtros disponibles en el panel de administración.
    list_filter = (
        "owner",
        "city",
        "province",
        "country",
    )
