
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    # Panel de administración de Django.
    path("admin/", admin.site.urls),

    # Direcciones de la aplicación de usuarios.
    path("usuarios/", include("users.urls")),
]