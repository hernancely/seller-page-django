from django.http import HttpResponse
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


def robots_txt(request):
    home = f"{request.scheme}://{request.get_host()}/"
    lines = [
        "User-agent: *",
        "Allow: /",
        f"Sitemap: {home}sitemap.xml",
    ]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain")


def sitemap_xml(request):
    home = f"{request.scheme}://{request.get_host()}/"
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"  <url><loc>{home}</loc></url>\n"
        "</urlset>\n"
    )
    return HttpResponse(xml, content_type="application/xml")


def llms_txt(request):
    site_config = SiteConfig.objects.first()
    numero = site_config.whatsapp_numero if site_config else ""
    body = f"""# Norcargueros

> Venta de motocarros de carga y repuestos originales en Cúcuta, Norte de Santander, Colombia.

Norcargueros vende motocarros de trabajo (motocargueros) y repuestos originales,
con financiación y soporte técnico directo. Atiende a comerciantes,
transportadores y emprendedores en Cúcuta y Norte de Santander.

## Contacto

- WhatsApp: +{numero}
- Ubicación: Cúcuta, Norte de Santander, Colombia
"""
    return HttpResponse(body, content_type="text/markdown; charset=utf-8")
