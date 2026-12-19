from django.urls import reverse_lazy
from django.views.generic import CreateView
from django.contrib.auth.models import User
from django.contrib.auth.views import LoginView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView

from .forms import OwnerRegistrationForm
from django.contrib.auth import login


class OwnerRegistrationView(CreateView):
    """
    Vista basada en clases para registrar nuevos propietarios.
    """

    model = User
    form_class = OwnerRegistrationForm
    template_name = "users/register.html"
    success_url = reverse_lazy("login")

    def form_valid(self, form):
        """
        Guarda el nuevo propietario e inicia automáticamente
        su sesión en SmartInvoice.
        """
        response = super().form_valid(form)

        # Iniciamos sesión con la cuenta recién creada.
        login(self.request, self.object)

        return response


class UserLoginView(LoginView):
    """
    Vista basada en clases para iniciar sesión.
    Django comprueba las credenciales del usuario.
    """

    template_name = "users/login.html"
    redirect_authenticated_user = True

class DashboardView(LoginRequiredMixin, TemplateView):
    """
    Página principal de SmartInvoice.
    Solo pueden acceder los usuarios autenticados.
    """

    template_name = "users/dashboard.html"
    login_url = "login"
