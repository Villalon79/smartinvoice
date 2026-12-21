from django.urls import path

from .views import (
    ClientListView,
    ClientCreateView,
    ClientUpdateView,
    ClientDeleteView,
)


urlpatterns = [
    # Listado de clientes del propietario.
    path(
        "",
        ClientListView.as_view(),
        name="client_list",
    ),

    # Formulario para registrar un nuevo cliente.
    path(
        "nuevo/",
        ClientCreateView.as_view(),
        name="client_create",
    ),

    # Formulario para editar un cliente existente.
    path(
        "editar/<int:pk>/",
        ClientUpdateView.as_view(),
        name="client_update",
    ),

    # Confirmación para eliminar un cliente.
    path(
        "eliminar/<int:pk>/",
        ClientDeleteView.as_view(),
        name="client_delete",
    ),
]