from rest_framework.response import Response
from rest_framework import status

from django.contrib.auth import authenticate, login, logout
from django.views.decorators.csrf import csrf_protect

from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.views.decorators.csrf import ensure_csrf_cookie
from django.utils.decorators import method_decorator
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny

from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from clients.models import Client
from companies.models import Company
from invoices.models import Invoice
from .serializers import ClientSerializer, CompanySerializer, InvoiceSerializer

from django.db.models import ProtectedError


@ensure_csrf_cookie
@api_view(["GET"])
@permission_classes([AllowAny])
def csrf_token(request):
    """
    Proporciona el token CSRF necesario para las peticiones
    del frontend.
    """
    return JsonResponse({
        "csrfToken": get_token(request)
    })


@csrf_protect
@api_view(["POST"])
@permission_classes([AllowAny])
def login_view(request):
    """
    Comprueba las credenciales e inicia la sesión del usuario.
    """

    username = request.data.get("username")
    password = request.data.get("password")

    if not username or not password:
        return Response(
            {"error": "Debes introducir usuario y contraseña."},
            status=400
        )

    user = authenticate(
        request=request._request,
        username=username,
        password=password
    )

    if user is None:
        return Response(
            {"error": "Usuario o contraseña incorrectos."},
            status=401
        )

    login(request._request, user)

    return Response({
        "message": "Inicio de sesión correcto.",
        "username": user.username
    })


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def current_user(request):
    """
    Devuelve los datos del usuario que tiene la sesión activa.
    """

    return Response({
        "id": request.user.id,
        "username": request.user.username,
        "email": request.user.email,
    })


@csrf_protect
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def logout_view(request):
    """
    Cierra la sesión del usuario autenticado.
    """

    logout(request._request)

    return Response({
        "message": "Sesión cerrada correctamente."
    })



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

    def destroy(self, request, *args, **kwargs):
        # Recuperamos el cliente que se quiere eliminar.
        instance = self.get_object()

        try:
            # Intentamos eliminarlo de la base de datos.
            self.perform_destroy(instance)

        except ProtectedError:
            # Devolvemos un mensaje si tiene facturas asociadas.
            return Response(
                {
                    "error": (
                        "No se puede eliminar este cliente porque "
                        "tiene facturas asociadas."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # Indicamos que la eliminación se ha realizado correctamente.
        return Response(status=status.HTTP_204_NO_CONTENT)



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

    def destroy(self, request, *args, **kwargs):
        # Recuperamos la empresa que se quiere eliminar.
        instance = self.get_object()

        try:
            # Intentamos eliminarla de la base de datos.
            self.perform_destroy(instance)

        except ProtectedError:
            # Protegemos las facturas asociadas a esta empresa.
            return Response(
                {
                    "error": (
                        "No se puede eliminar esta empresa porque "
                        "tiene facturas asociadas."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # Indicamos que la eliminación se ha realizado correctamente.
        return Response(status=status.HTTP_204_NO_CONTENT)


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

     