from django.urls import path

from . import views

app_name = "catalog"

urlpatterns = [
    path("", views.LandingView.as_view(), name="landing"),
    path("repuestos/filtro/", views.PartsFilterView.as_view(), name="parts_filter"),
    path("robots.txt", views.robots_txt, name="robots_txt"),
    path("sitemap.xml", views.sitemap_xml, name="sitemap_xml"),
    path("llms.txt", views.llms_txt, name="llms_txt"),
]
