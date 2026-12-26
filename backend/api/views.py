
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from clients.models import Client
from companies.models import Company
from invoices.models import Invoice
from .serializers import ClientSerializer, CompanySerializer, InvoiceSerializer


 


class ClientViewSet(viewsets.ModelViewSet):
    """
    Permite consultar, crear, modificar y eliminar clientes
    mediante la API REST.

    Cada usuario solo puede gestionar sus propios clientes.
    """

    serializer_class = ClientSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Client.objects.filter(
            owner=self.request.user
        )

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class CompanyViewSet(viewsets.ModelViewSet):
    """
    Permite consultar, crear, modificar y eliminar empresas
    mediante la API REST.

    Cada usuario solo puede gestionar sus propias empresas.
    """

    serializer_class = CompanySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Company.objects.filter(
            owner=self.request.user
        )

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class InvoiceViewSet(viewsets.ModelViewSet):
    """
    Permite consultar las facturas mediante la API REST.

    Cada usuario solo puede consultar las facturas
    de sus propias empresas.
    """

    serializer_class = InvoiceSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Invoice.objects.filter(
            company__owner=self.request.user
        ).select_related(
            "company", "client"
        ).prefetch_related(
            "lines"
        )

     