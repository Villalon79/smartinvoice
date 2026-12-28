
from django.contrib import admin
from django.urls import path, include

# Importaciones necesarias para servir archivos multimedia.
from django.conf import settings
from django.conf.urls.static import static


# Rutas principales del proyecto.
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

# Permite servir archivos multimedia durante el desarrollo.
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
