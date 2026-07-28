from django.views.generic import TemplateView

from .models import Motocarro


class LandingView(TemplateView):
    template_name = "pages/landing.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["motocarros"] = Motocarro.objects.prefetch_related("specs")
        return context
