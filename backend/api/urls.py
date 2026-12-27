from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import (
    ClientViewSet,
    CompanyViewSet,
    InvoiceViewSet,
    csrf_token,
    login_view,
    current_user,
    logout_view,
)

# El router genera automáticamente las URL del CRUD.
router = DefaultRouter()

router.register("clients", ClientViewSet, basename="client")
router.register("companies", CompanyViewSet, basename="company")
router.register("invoices", InvoiceViewSet, basename="invoice")

urlpatterns = [
    path("csrf/", csrf_token, name="csrf-token"),
    path("login/", login_view, name="api-login"),
    path("logout/", logout_view, name="api-logout"),
    path("me/", current_user, name="current-user"),
] + router.urls