

from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView 

from .models import Company
from .forms import CompanyForm


class CompanyListView(LoginRequiredMixin, ListView):
    """
    Vista basada en clases para mostrar las empresas
    pertenecientes al propietario que ha iniciado sesión.
    """

    model = Company
    template_name = "companies/company_list.html"
    context_object_name = "companies"
    login_url = "login"

    def get_queryset(self):
        """
        Filtra las empresas para que cada propietario
        únicamente pueda consultar las suyas.
        """
        return Company.objects.filter(owner=self.request.user)


class CompanyCreateView(LoginRequiredMixin, CreateView):
    """
    Vista basada en clases para registrar nuevas empresas.
    """

    model = Company
    form_class = CompanyForm
    template_name = "companies/company_form.html"
    success_url = reverse_lazy("company_list")
    login_url = "login"

    def form_valid(self, form):
        """
        Asigna automáticamente como propietario al usuario
        que ha iniciado sesión antes de guardar la empresa.
        """
        form.instance.owner = self.request.user

        return super().form_valid(form)



class CompanyUpdateView(LoginRequiredMixin, UpdateView):
    """
    Vista basada en clases para editar los datos de una empresa.
    """

    model = Company
    form_class = CompanyForm
    template_name = "companies/company_form.html"
    success_url = reverse_lazy("company_list")
    login_url = "login"

    def get_queryset(self):
        """
        Impide que un propietario pueda editar empresas
        que pertenecen a otros usuarios.
        """
        return Company.objects.filter(owner=self.request.user)



class CompanyDeleteView(LoginRequiredMixin, DeleteView):
    """
    Vista basada en clases para eliminar una empresa.
    """

    model = Company
    template_name = "companies/company_confirm_delete.html"
    success_url = reverse_lazy("company_list")
    login_url = "login"

    def get_queryset(self):
        """
        Permite eliminar únicamente empresas del propietario
        que ha iniciado sesión.
        """
        return Company.objects.filter(owner=self.request.user)

