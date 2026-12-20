

from django.urls import path

from .views import (
    CompanyListView,
    CompanyCreateView,
    CompanyUpdateView,
    CompanyDeleteView,
)


urlpatterns = [
    path("", CompanyListView.as_view(), name="company_list"),

    path(
        "nueva/",
        CompanyCreateView.as_view(),
        name="company_create",
    ),

    path(
        "editar/<int:pk>/",
        CompanyUpdateView.as_view(),
        name="company_update",
    ),

    path(
        "eliminar/<int:pk>/",
        CompanyDeleteView.as_view(),
        name="company_delete",
    ),
]
