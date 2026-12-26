from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, DetailView, UpdateView,  DeleteView

from companies.models import Company
from .models import Invoice
from .forms import InvoiceForm, InvoiceLineFormSet
from django.db import transaction
from django.http import HttpResponseRedirect

from django.http import HttpResponse
from .pdf import generar_factura_pdf


class InvoiceCompanyListView(LoginRequiredMixin, ListView):
    """
    Muestra las empresas del propietario para que pueda
    seleccionar desde cuál quiere gestionar sus facturas.
    """

    model = Company
    template_name = "invoices/invoice_company_list.html"
    context_object_name = "companies"
    login_url = "login"

    def get_queryset(self):
        """
        Muestra únicamente las empresas del usuario autenticado.
        """
        return Company.objects.filter(owner=self.request.user)


class InvoiceListView(LoginRequiredMixin, ListView):
    """
    Muestra las facturas emitidas por una empresa concreta.
    """

    model = Invoice
    template_name = "invoices/invoice_list.html"
    context_object_name = "invoices"
    login_url = "login"

    def get_queryset(self):
        """
        Filtra las facturas por empresa y comprueba que
        dicha empresa pertenece al usuario autenticado.
        """
        return Invoice.objects.filter(
            company_id=self.kwargs["company_pk"],
            company__owner=self.request.user
        ).select_related("company", "client").order_by("-issue_date")

    def get_context_data(self, **kwargs):
        """
        Añade al contexto la empresa seleccionada
        para mostrar su nombre en la plantilla.
        """
        context = super().get_context_data(**kwargs)

        context["company"] = Company.objects.get(
            pk=self.kwargs["company_pk"],
            owner=self.request.user
        )

        return context


class InvoiceCreateView(LoginRequiredMixin, CreateView):
    """
    Vista para registrar una factura junto con sus conceptos.
    """

    model = Invoice
    form_class = InvoiceForm
    template_name = "invoices/invoice_form.html"
    login_url = "login"

    def get_form_kwargs(self):
        """
        Envía el propietario autenticado al formulario
        para mostrar sus clientes.
        """
        kwargs = super().get_form_kwargs()
        kwargs["owner"] = self.request.user
        return kwargs

    def get_initial(self):
        """
        Recupera los datos bancarios de la empresa seleccionada
        y los incorpora automáticamente al formulario de factura.
        """
        initial = super().get_initial()

        company = Company.objects.get(
            pk=self.kwargs["company_pk"],
            owner=self.request.user
           )

        initial["bank_details"] = (
            f"Titular: {company.bank_account_holder}\n"
            f"IBAN: {company.iban}"
           )

        return initial

    def get_context_data(self, **kwargs):
        """
        Añade el formulario de líneas al contexto de la página.
        """
        context = super().get_context_data(**kwargs)

        if self.request.POST:
            context["line_formset"] = InvoiceLineFormSet(
                self.request.POST
            )
        else:
            context["line_formset"] = InvoiceLineFormSet()

        return context

    def form_valid(self, form):
       """
       Guarda la factura y sus líneas en una misma operación.
       También conserva una copia de los datos del cliente
       para mantener la información original en facturas históricas.
       """
       self.company = Company.objects.get(
          pk=self.kwargs["company_pk"],
          owner=self.request.user
       )

       form.instance.company = self.company

       # Recuperamos el cliente seleccionado en el formulario.
       client = form.cleaned_data["client"]

       # Copiamos sus datos fiscales y de contacto.
       form.instance.client_data = {
          "name": client.name,
          "tax_id": client.tax_id,
          "address": client.address,
          "postal_code": client.postal_code,
          "city": client.city,
          "province": client.province,
          "country": client.country,
          "email": client.email,
          "phone": client.phone,
       }

       context = self.get_context_data()
       line_formset = context["line_formset"]

       if line_formset.is_valid():
          with transaction.atomic():
             self.object = form.save()

             line_formset.instance = self.object
             line_formset.save()

          return HttpResponseRedirect(self.get_success_url())

       return self.form_invalid(form)
    
    def get_success_url(self):
        """
        Regresa al listado de facturas de la empresa.
        """
        return reverse_lazy(
            "invoice_list",
            kwargs={"company_pk": self.kwargs["company_pk"]}
        )


class InvoiceUpdateView(LoginRequiredMixin, UpdateView):
    """
    Permite editar una factura existente y sus conceptos.
    Solo se pueden modificar facturas de empresas del usuario
    que ha iniciado sesión.
    """

    model = Invoice
    form_class = InvoiceForm
    template_name = "invoices/invoice_form.html"
    login_url = "login"

    def get_queryset(self):
        return Invoice.objects.filter(
            company__owner=self.request.user,
            company_id=self.kwargs["company_pk"]
        )

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["owner"] = self.request.user
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        if "line_formset" not in context:
            if self.request.POST:
                context["line_formset"] = InvoiceLineFormSet(
                    self.request.POST,
                    instance=self.object
                )
            else:
                context["line_formset"] = InvoiceLineFormSet(
                    instance=self.object
                )

        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()

        form = self.get_form()

        line_formset = InvoiceLineFormSet(
            request.POST,
            instance=self.object
        )

        if form.is_valid() and line_formset.is_valid():
            return self.forms_valid(form, line_formset)

        return self.forms_invalid(form, line_formset)

    def forms_valid(self, form, line_formset):
        """
        Guarda la factura y sus conceptos conjuntamente.
        Si cambia el cliente, actualiza su copia de datos históricos.
        """

        cliente_anterior_id = self.object.client_id
        cliente_seleccionado = form.cleaned_data["client"]

        with transaction.atomic():
            self.object = form.save(commit=False)

            if cliente_seleccionado.pk != cliente_anterior_id:
                self.object.client_data = {
                    "name": cliente_seleccionado.name,
                    "tax_id": cliente_seleccionado.tax_id,
                    "address": cliente_seleccionado.address,
                    "postal_code": cliente_seleccionado.postal_code,
                    "city": cliente_seleccionado.city,
                    "province": cliente_seleccionado.province,
                    "country": cliente_seleccionado.country,
                    "email": cliente_seleccionado.email,
                    "phone": cliente_seleccionado.phone,
                }

            self.object.save()
            form.save_m2m()

            line_formset.instance = self.object
            line_formset.save()

        return HttpResponseRedirect(self.get_success_url())

    def forms_invalid(self, form, line_formset):
        context = self.get_context_data(
            form=form,
            line_formset=line_formset
        )
        return self.render_to_response(context)

    def get_success_url(self):
        return reverse_lazy(
            "invoice_list",
            kwargs={"company_pk": self.kwargs["company_pk"]}
        )


class InvoiceDeleteView(LoginRequiredMixin, DeleteView):
    """
    Permite eliminar una factura y sus conceptos asociados.
    Solo el propietario de la empresa puede eliminarla.
    """

    model = Invoice
    template_name = "invoices/invoice_confirm_delete.html"
    login_url = "login"

    def get_queryset(self):
        return Invoice.objects.filter(
            company__owner=self.request.user,
            company_id=self.kwargs["company_pk"]
        )

    def get_success_url(self):
        return reverse_lazy(
            "invoice_list",
            kwargs={"company_pk": self.kwargs["company_pk"]}
        )

    
class InvoiceDetailView(LoginRequiredMixin, DetailView):
    """
    Muestra el detalle de una factura utilizando los datos
    del cliente y de la empresa guardados en la factura.
    """

    model = Invoice
    template_name = "invoices/invoice_detail.html"
    context_object_name = "invoice"
    login_url = "login"

    def get_queryset(self):
        """
        Garantiza que el usuario solo pueda consultar
        facturas de sus propias empresas.
        """
        return Invoice.objects.filter(
            company__owner=self.request.user
        ).select_related(
            "company",
            "client"
        ).prefetch_related("lines")


class InvoicePDFView(LoginRequiredMixin, DetailView):
    """
    Genera y devuelve el PDF de una factura.
    Solo permite descargar facturas pertenecientes
    a empresas del usuario que ha iniciado sesión.
    """

    model = Invoice
    login_url = "login"

    def get_queryset(self):
        return Invoice.objects.filter(
            company__owner=self.request.user
        ).select_related(
            "company", "client"
        ).prefetch_related("lines")

    def render_to_response(self, context, **response_kwargs):
        invoice = self.object

        # Generar el documento PDF.
        pdf = generar_factura_pdf(invoice)

        # Preparar la respuesta HTTP para descargarlo.
        response = HttpResponse(
            pdf.getvalue(),
            content_type="application/pdf"
        )

        response["Content-Disposition"] = (
            f'attachment; filename="factura_{invoice.number}.pdf"'
        )

        return response