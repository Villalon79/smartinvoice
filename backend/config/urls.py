from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),

    # Aplicación de usuarios.
    path("usuarios/", include("users.urls")),

    # Aplicación de empresas.
    path("empresas/", include("companies.urls")),

    # Aplicación de clientes.
    path("clientes/", include("clients.urls")),

    # Aplicación de facturas.
    path("facturas/", include("invoices.urls")),

    # Aplicación de la API REST.
    path("api/", include("api.urls")),
]