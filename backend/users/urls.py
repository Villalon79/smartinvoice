
from django.urls import path
from django.contrib.auth.views import LogoutView

from .views import (
    OwnerRegistrationView,
    UserLoginView,
    DashboardView,
)

urlpatterns = [
    # Página principal de SmartInvoice.
    path(
        "inicio/",
        DashboardView.as_view(),
        name="dashboard"
    ),

    # Registro de nuevos propietarios.
    path(
        "registro/",
        OwnerRegistrationView.as_view(),
        name="register"
    ),

    # Inicio de sesión.
    path(
        "login/",
        UserLoginView.as_view(),
        name="login"
    ),

    # Cierre de sesión.
    path(
        "logout/",
        LogoutView.as_view(next_page="login"),
        name="logout"
    ),
]
