from rest_framework.routers import DefaultRouter
from .views import ClientViewSet, CompanyViewSet, InvoiceViewSet

# El router genera automáticamente las URL del CRUD.
router = DefaultRouter()

router.register("clients", ClientViewSet, basename="client")
router.register("companies", CompanyViewSet, basename="company")
router.register("invoices", InvoiceViewSet, basename="invoice")

urlpatterns = router.urls