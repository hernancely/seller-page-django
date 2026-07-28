from django.urls import path

from . import views

app_name = "catalog"

urlpatterns = [
    path("", views.LandingView.as_view(), name="landing"),
    path("repuestos/filtro/", views.PartsFilterView.as_view(), name="parts_filter"),
]
