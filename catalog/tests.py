from django.contrib import admin
from django.contrib.auth import get_user_model
from django.test import TestCase

from catalog.admin import SiteConfigAdmin
from catalog.models import CategoriaRepuesto, Motocarro, Repuesto, SiteConfig, Spec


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


class SiteConfigModelTest(TestCase):
    def test_imagen_url_properties_fall_back_to_picsum_when_no_image(self):
        config = SiteConfig.objects.create()
        self.assertEqual(
            config.hero_imagen_url, "https://picsum.photos/seed/norcargueros-hero/1200/840"
        )
        self.assertEqual(
            config.nosotros_imagen_url, "https://picsum.photos/seed/norcargueros-nosotros/900/800"
        )
        self.assertEqual(
            config.mapa_imagen_url, "https://picsum.photos/seed/norcargueros-mapa/900/640"
        )

    def test_whatsapp_numero_defaults_to_current_number(self):
        config = SiteConfig.objects.create()
        self.assertEqual(config.whatsapp_numero, "573133053895")


class WhatsappUrlFilterTest(TestCase):
    def test_builds_encoded_wa_me_link(self):
        from catalog.templatetags.catalog_extras import whatsapp_url

        self.assertEqual(
            whatsapp_url("573133053895", "Hola, quiero información sobre motocarros"),
            "https://wa.me/573133053895?text=Hola%2C%20quiero%20informaci%C3%B3n%20sobre%20motocarros",
        )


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

    def test_one_site_config_seeded(self):
        self.assertEqual(SiteConfig.objects.count(), 1)


class AdminRegistrationTest(TestCase):
    def test_models_registered(self):
        self.assertIn(Motocarro, admin.site._registry)
        self.assertIn(CategoriaRepuesto, admin.site._registry)
        self.assertIn(Repuesto, admin.site._registry)
        self.assertIn(SiteConfig, admin.site._registry)

    def test_motocarro_changelist_loads(self):
        User = get_user_model()
        user = User.objects.create_superuser("admin", "admin@example.com", "adminpass123")
        self.client.force_login(user)
        response = self.client.get("/admin/catalog/motocarro/")
        self.assertEqual(response.status_code, 200)

    def test_site_config_has_add_permission_false_once_row_exists(self):
        site_config_admin = SiteConfigAdmin(SiteConfig, admin.site)
        self.assertFalse(site_config_admin.has_add_permission(None))


from django.urls import reverse


class LandingViewTest(TestCase):
    def test_landing_page_returns_200(self):
        response = self.client.get(reverse("catalog:landing"))
        self.assertEqual(response.status_code, 200)

    def test_landing_page_shows_brand_and_whatsapp(self):
        response = self.client.get(reverse("catalog:landing"))
        self.assertContains(response, "NORCARGUEROS")
        self.assertContains(response, "https://wa.me/573133053895")

    def test_whatsapp_number_is_editable_from_site_config(self):
        SiteConfig.objects.update(whatsapp_numero="573000000000")
        response = self.client.get(reverse("catalog:landing"))
        self.assertContains(response, "https://wa.me/573000000000")
        self.assertNotContains(response, "573133053895")

    def test_gtm_container_is_rendered(self):
        response = self.client.get(reverse("catalog:landing"))
        self.assertContains(response, "GTM-KHN9NB6H")
        self.assertContains(response, "googletagmanager.com/gtm.js")
        self.assertContains(response, "googletagmanager.com/ns.html")

    def test_gtm_is_omitted_when_disabled_in_site_config(self):
        SiteConfig.objects.update(gtm_id="")
        response = self.client.get(reverse("catalog:landing"))
        self.assertNotContains(response, "googletagmanager.com")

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
        self.assertContains(response, "573133053895")
        self.assertContains(response, "Cúcuta, Norte de Santander")

    def test_contact_section_has_no_form(self):
        response = self.client.get(reverse("catalog:landing"))
        self.assertNotContains(response, "<form")

    def test_images_render_with_alt_text(self):
        response = self.client.get(reverse("catalog:landing"))
        self.assertContains(response, "<img")
        self.assertContains(response, 'alt="Motocarro MTC 200')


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


class EnsureDefaultAdminTest(TestCase):
    def test_creates_admin_with_expected_credentials(self):
        from catalog.startup import ensure_default_admin

        ensure_default_admin()
        User = get_user_model()
        admin = User.objects.get(username="Administrador")
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)
        self.assertTrue(admin.check_password("Ct2010**"))

    def test_idempotent_when_called_twice(self):
        from catalog.startup import ensure_default_admin

        ensure_default_admin()
        ensure_default_admin()
        User = get_user_model()
        self.assertEqual(User.objects.filter(username="Administrador").count(), 1)
