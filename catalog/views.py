from django.shortcuts import render
from django.views.generic import TemplateView, View

from .models import CategoriaRepuesto, Motocarro, Repuesto, SiteConfig


class LandingView(TemplateView):
    template_name = "pages/landing.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["motocarros"] = Motocarro.objects.prefetch_related("specs")
        context["categorias"] = CategoriaRepuesto.objects.all()
        context["repuestos"] = Repuesto.objects.select_related("categoria")
        context["categoria_activa"] = None
        context["site_config"] = SiteConfig.objects.first()
        context["beneficios"] = [
            {"titulo": "Trámite rápido", "desc": "Aprobación en pocos días hábiles"},
            {"titulo": "Cuotas flexibles", "desc": "Planes ajustados a tu flujo de caja"},
            {"titulo": "Respaldo directo", "desc": "Asesoría de Norcargueros durante todo el crédito"},
        ]
        return context


class PartsFilterView(View):
    def get(self, request):
        categoria_slug = request.GET.get("categoria") or None
        repuestos = Repuesto.objects.select_related("categoria")
        if categoria_slug:
            repuestos = repuestos.filter(categoria__slug=categoria_slug)
        return render(
            request,
            "organisms/parts_grid.html",
            {
                "repuestos": repuestos,
                "categorias": CategoriaRepuesto.objects.all(),
                "categoria_activa": categoria_slug,
            },
        )
