from django.contrib import admin
from django.contrib.auth import get_user_model
from django.test import TestCase

from catalog.models import CategoriaRepuesto, Motocarro, Repuesto, Spec


class MotocarroModelTest(TestCase):
    def test_imagen_url_falls_back_to_picsum_when_no_image(self):
        m = Motocarro.objects.create(nombre="Test MTC", slug="test-mtc", descripcion="x")
        self.assertEqual(m.imagen_url, "https://picsum.photos/seed/test-mtc/640/440")

    def test_specs_are_ordered_by_orden(self):
        m = Motocarro.objects.create(nombre="Test MTC", slug="test-mtc-specs", descripcion="x")
        Spec.objects.create(motocarro=m, label="Tanque", value="12 L", orden=2)
        Spec.objects.create(motocarro=m, label="Motor", value="200cc", orden=1)
        self.assertEqual(list(m.specs.values_list("label", flat=True)), ["Motor", "Tanque"])


class RepuestoModelTest(TestCase):
    def test_imagen_url_falls_back_to_picsum_when_no_image(self):
        categoria = CategoriaRepuesto.objects.create(nombre="Test Category", slug="test-category")
        r = Repuesto.objects.create(nombre="Pistones", slug="pistones", descripcion="x", categoria=categoria)
        self.assertEqual(r.imagen_url, "https://picsum.photos/seed/pistones/400/320")


class SeedDataTest(TestCase):
    def test_three_motocarros_seeded_with_specs(self):
        self.assertEqual(Motocarro.objects.count(), 3)
        mtc200 = Motocarro.objects.get(slug="mtc-200")
        self.assertEqual(mtc200.specs.count(), 5)
        self.assertEqual(mtc200.specs.first().label, "Motor")

    def test_four_categorias_and_repuestos_seeded(self):
        self.assertEqual(CategoriaRepuesto.objects.count(), 4)
        self.assertEqual(Repuesto.objects.count(), 4)
        self.assertTrue(Repuesto.objects.filter(slug="motor", categoria__slug="motor").exists())


class AdminRegistrationTest(TestCase):
    def test_models_registered(self):
        self.assertIn(Motocarro, admin.site._registry)
        self.assertIn(CategoriaRepuesto, admin.site._registry)
        self.assertIn(Repuesto, admin.site._registry)

    def test_motocarro_changelist_loads(self):
        User = get_user_model()
        user = User.objects.create_superuser("admin", "admin@example.com", "adminpass123")
        self.client.force_login(user)
        response = self.client.get("/admin/catalog/motocarro/")
        self.assertEqual(response.status_code, 200)


from django.urls import reverse


class LandingViewTest(TestCase):
    def test_landing_page_returns_200(self):
        response = self.client.get(reverse("catalog:landing"))
        self.assertEqual(response.status_code, 200)

    def test_landing_page_shows_brand_and_whatsapp(self):
        response = self.client.get(reverse("catalog:landing"))
        self.assertContains(response, "NORCARGUEROS")
        self.assertContains(response, "https://wa.me/573133053895")

    def test_hero_shows_headline_and_ctas(self):
        response = self.client.get(reverse("catalog:landing"))
        self.assertContains(response, "FUERZA PARA")
        self.assertContains(response, "TU NEGOCIO")
        self.assertContains(response, "Cotizar por WhatsApp")

    def test_models_and_specs_render(self):
        response = self.client.get(reverse("catalog:landing"))
        self.assertContains(response, "MTC 200")
        self.assertContains(response, "MTC 250")
        self.assertContains(response, "MTC 300")
        self.assertContains(response, "600 kg")
        self.assertContains(response, "Carga liviana")

    def test_financing_benefits_render(self):
        response = self.client.get(reverse("catalog:landing"))
        self.assertContains(response, "Trámite rápido")
        self.assertContains(response, "Cuotas flexibles")
        self.assertContains(response, "Respaldo directo")

    def test_about_and_contact_content(self):
        response = self.client.get(reverse("catalog:landing"))
        self.assertContains(response, "Trabajamos donde tú trabajas")
        self.assertContains(response, "313 305 3895")
        self.assertContains(response, "Cúcuta, Norte de Santander")

    def test_contact_section_has_no_form(self):
        response = self.client.get(reverse("catalog:landing"))
        self.assertNotContains(response, "<form")


class PartsFilterViewTest(TestCase):
    def test_no_filter_returns_all_repuestos(self):
        response = self.client.get(reverse("catalog:parts_filter"))
        self.assertContains(response, "Motor")
        self.assertContains(response, "Frenos y suspensión")
        self.assertContains(response, "Eléctricos")
        self.assertContains(response, "Carrocería y cabinas")

    def test_filter_by_categoria_returns_only_matching(self):
        response = self.client.get(reverse("catalog:parts_filter"), {"categoria": "motor"})
        self.assertContains(response, "Pistones, cilindros")
        self.assertNotContains(response, "Baterías, luces, arranque")

    def test_filter_by_unknown_categoria_returns_empty_state(self):
        response = self.client.get(reverse("catalog:parts_filter"), {"categoria": "no-existe"})
        self.assertContains(response, "No hay repuestos en esta categoría")


class LandingPartsGridTest(TestCase):
    def test_landing_shows_filter_pills_and_swap_target(self):
        response = self.client.get(reverse("catalog:landing"))
        self.assertContains(response, "hx-get")
        self.assertContains(response, 'id="parts-grid"')
        self.assertContains(response, "Consultar disponibilidad de repuesto")


class SeoTest(TestCase):
    def test_title_and_meta(self):
        response = self.client.get(reverse("catalog:landing"))
        self.assertContains(
            response,
            "<title>Norcargueros | Motocarros y Repuestos en Cúcuta, Norte de Santander</title>",
        )
        self.assertContains(response, 'name="description"')
        self.assertContains(response, 'rel="canonical"')
        self.assertContains(response, 'property="og:locale" content="es_CO"')

    def test_json_ld_schema(self):
        response = self.client.get(reverse("catalog:landing"))
        self.assertContains(response, '"@type": "AutoDealer"')
        self.assertContains(response, '"telephone": "+573133053895"')

    def test_single_h1(self):
        response = self.client.get(reverse("catalog:landing"))
        self.assertEqual(response.content.decode().count("<h1"), 1)
