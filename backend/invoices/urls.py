from django.urls import path

from .views import (
    InvoiceCompanyListView,
    InvoiceListView,
    InvoiceCreateView,
    InvoiceDetailView,
    InvoiceUpdateView,
    InvoiceDeleteView,
    InvoicePDFView,
)


urlpatterns = [
    # Selección de la empresa cuyas facturas queremos consultar.
    path(
        "",
        InvoiceCompanyListView.as_view(),
        name="invoice_company_list",
    ),

    # Listado de facturas de una empresa concreta.
    path(
        "empresa/<int:company_pk>/",
        InvoiceListView.as_view(),
        name="invoice_list",
    ),

    # Formulario para crear una factura de una empresa concreta.
    path(
        "empresa/<int:company_pk>/nueva/",
        InvoiceCreateView.as_view(),
        name="invoice_create",
    ),

    path(
    "detalle/<int:pk>/",
    InvoiceDetailView.as_view(),
    name="invoice_detail",
    ),

    path(
    "empresa/<int:company_pk>/editar/<int:pk>/",
    InvoiceUpdateView.as_view(),
    name="invoice_update",
    ),

    path(
    "empresa/<int:company_pk>/eliminar/<int:pk>/",
    InvoiceDeleteView.as_view(),
    name="invoice_delete",
    ),

    path(
    "empresa/<int:company_pk>/factura/<int:pk>/pdf/",
    InvoicePDFView.as_view(),
    name="invoice_pdf",
    ),
]