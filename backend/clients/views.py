
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView

from .models import Client
from .forms import ClientForm


class ClientListView(LoginRequiredMixin, ListView):
    """
    Vista basada en clases para mostrar los clientes
    asociados al propietario que ha iniciado sesión.
    """

    model = Client
    template_name = "clients/client_list.html"
    context_object_name = "clients"
    login_url = "login"

    def get_queryset(self):
        """
        Filtra los clientes para que cada propietario
        únicamente pueda consultar los suyos.
        """
        return Client.objects.filter(owner=self.request.user)


class ClientCreateView(LoginRequiredMixin, CreateView):
    """
    Vista basada en clases para registrar nuevos clientes.
    """

    model = Client
    form_class = ClientForm
    template_name = "clients/client_form.html"
    success_url = reverse_lazy("client_list")
    login_url = "login"

    def form_valid(self, form):
        """
        Asigna automáticamente como propietario al usuario
        que ha iniciado sesión antes de guardar el cliente.
        """
        form.instance.owner = self.request.user

        return super().form_valid(form)


class ClientUpdateView(LoginRequiredMixin, UpdateView):
    """
    Vista basada en clases para editar los datos de un cliente.
    """

    model = Client
    form_class = ClientForm
    template_name = "clients/client_form.html"
    success_url = reverse_lazy("client_list")
    login_url = "login"

    def get_queryset(self):
        """
        Impide que un propietario pueda editar clientes
        que pertenecen a otros usuarios.
        """
        return Client.objects.filter(owner=self.request.user)


class ClientDeleteView(LoginRequiredMixin, DeleteView):
    """
    Vista basada en clases para eliminar clientes.
    """

    model = Client
    template_name = "clients/client_confirm_delete.html"
    success_url = reverse_lazy("client_list")
    login_url = "login"

    def get_queryset(self):
        """
        Permite eliminar únicamente clientes del propietario
        que ha iniciado sesión.
        """
        return Client.objects.filter(owner=self.request.user)