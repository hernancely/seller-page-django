from django.contrib import admin
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings

from catalog.admin import SiteConfigAdmin
from catalog.models import CategoriaRepuesto, Motocarro, Repuesto, SiteConfig, Spec

TINY_GIF = (
    b"GIF87a\x01\x00\x01\x00\x80\x01\x00\xff\xff\xff\x00\x00\x00,\x00\x00\x00\x00"
    b"\x01\x00\x01\x00\x00\x02\x02D\x01\x00;"
)


class MotocarroModelTest(TestCase):
    def test_imagen_url_is_none_when_no_image_uploaded(self):
        m = Motocarro.objects.create(nombre="Test MTC", slug="test-mtc", descripcion="x")
        self.assertIsNone(m.imagen_url)

    def test_specs_are_ordered_by_orden(self):
        m = Motocarro.objects.create(nombre="Test MTC", slug="test-mtc-specs", descripcion="x")
        Spec.objects.create(motocarro=m, label="Tanque", value="12 L", orden=2)
        Spec.objects.create(motocarro=m, label="Motor", value="200cc", orden=1)
        self.assertEqual(list(m.specs.values_list("label", flat=True)), ["Motor", "Tanque"])


class RepuestoModelTest(TestCase):
    def test_imagen_url_is_none_when_no_image_uploaded(self):
        categoria = CategoriaRepuesto.objects.create(nombre="Test Category", slug="test-category")
        r = Repuesto.objects.create(nombre="Pistones", slug="pistones", descripcion="x", categoria=categoria)
        self.assertIsNone(r.imagen_url)


class SiteConfigModelTest(TestCase):
    def test_imagen_url_properties_are_none_when_no_image_uploaded(self):
        config = SiteConfig.objects.create()
        self.assertIsNone(config.hero_imagen_url)
        self.assertIsNone(config.nosotros_imagen_url)

    def test_whatsapp_numero_defaults_to_current_number(self):
        config = SiteConfig.objects.create()
        self.assertEqual(config.whatsapp_numero, "573133053895")

    def test_defaults_include_real_address_hours_and_coordinates(self):
        from datetime import time

        config = SiteConfig.objects.create()
        self.assertEqual(config.direccion, "Calle 7, Barrio Latino, Cúcuta")
        self.assertEqual(str(config.mapa_lat), "7.8907846")
        self.assertEqual(str(config.mapa_lng), "-72.4999071")
        self.assertEqual(config.horario_semana_apertura, time(8, 0))
        self.assertEqual(config.horario_semana_cierre, time(18, 0))
        self.assertEqual(config.horario_sabado_apertura, time(8, 0))
        self.assertEqual(config.horario_sabado_cierre, time(14, 0))

    def test_mapa_embed_url_uses_coordinates(self):
        config = SiteConfig.objects.create()
        self.assertEqual(
            config.mapa_embed_url,
            "https://maps.google.com/maps?q=7.8907846,-72.4999071&z=16&output=embed",
        )

    def test_mapa_link_url_uses_coordinates(self):
        config = SiteConfig.objects.create()
        self.assertEqual(
            config.mapa_link_url, "https://www.google.com/maps?q=7.8907846,-72.4999071"
        )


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

    def test_contact_section_shows_real_map_embed(self):
        response = self.client.get(reverse("catalog:landing"))
        self.assertContains(
            response,
            '<iframe src="https://maps.google.com/maps?q=7.8907846,-72.4999071&amp;z=16&amp;output=embed"',
        )
        self.assertContains(
            response, 'href="https://www.google.com/maps?q=7.8907846,-72.4999071"'
        )

    def test_contact_section_shows_address_and_hours(self):
        response = self.client.get(reverse("catalog:landing"))
        self.assertContains(response, "Calle 7, Barrio Latino, Cúcuta")
        self.assertContains(response, "8:00 a.m.")
        self.assertContains(response, "6:00 p.m.")
        self.assertContains(response, "2:00 p.m.")

    def test_contact_section_has_no_form(self):
        response = self.client.get(reverse("catalog:landing"))
        self.assertNotContains(response, "<form")

    def test_placeholder_shown_when_no_image_uploaded(self):
        # Seed data ships with no uploaded files, so every image slot must
        # fall back to the honest gray placeholder instead of a stock photo.
        response = self.client.get(reverse("catalog:landing"))
        self.assertNotContains(response, "<img")
        self.assertContains(response, "foto del motocarro")
        self.assertContains(response, "foto del repuesto")

    def test_real_image_renders_with_alt_text_when_uploaded(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp_media:
            with override_settings(MEDIA_ROOT=tmp_media):
                mtc200 = Motocarro.objects.get(slug="mtc-200")
                mtc200.imagen = SimpleUploadedFile("mtc200.gif", TINY_GIF, content_type="image/gif")
                mtc200.save()
                response = self.client.get(reverse("catalog:landing"))
                self.assertContains(response, "<img")
                self.assertContains(response, 'alt="Motocarro MTC 200')
                self.assertContains(response, "mtc200")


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

    def test_canonical_is_self_referencing(self):
        response = self.client.get(reverse("catalog:landing"))
        self.assertContains(response, '<link rel="canonical" href="http://testserver/">')
        self.assertNotContains(response, "norcargueros.com")

    def test_json_ld_schema(self):
        response = self.client.get(reverse("catalog:landing"))
        self.assertContains(response, '"@type": "AutoDealer"')
        self.assertContains(response, '"telephone": "+573133053895"')

    def test_json_ld_schema_includes_self_referencing_url(self):
        response = self.client.get(reverse("catalog:landing"))
        self.assertContains(response, '"url": "http://testserver/"')

    def test_json_ld_schema_includes_address_geo_and_hours(self):
        import json
        import re

        response = self.client.get(reverse("catalog:landing"))
        match = re.search(
            r'<script type="application/ld\+json">\s*(.*?)\s*</script>',
            response.content.decode(),
            re.DOTALL,
        )
        data = json.loads(match.group(1))

        self.assertEqual(data["address"]["streetAddress"], "Calle 7, Barrio Latino, Cúcuta")
        self.assertEqual(data["geo"], {
            "@type": "GeoCoordinates",
            "latitude": 7.8907846,
            "longitude": -72.4999071,
        })
        self.assertEqual(
            data["openingHoursSpecification"],
            [
                {
                    "@type": "OpeningHoursSpecification",
                    "dayOfWeek": [
                        "Monday", "Tuesday", "Wednesday", "Thursday", "Friday",
                    ],
                    "opens": "08:00",
                    "closes": "18:00",
                },
                {
                    "@type": "OpeningHoursSpecification",
                    "dayOfWeek": ["Saturday"],
                    "opens": "08:00",
                    "closes": "14:00",
                },
            ],
        )

    def test_json_ld_schema_includes_image_when_hero_image_uploaded(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp_media:
            with override_settings(MEDIA_ROOT=tmp_media):
                config = SiteConfig.objects.first()
                config.hero_imagen = SimpleUploadedFile(
                    "hero.gif", TINY_GIF, content_type="image/gif"
                )
                config.save()
                response = self.client.get(reverse("catalog:landing"))
                self.assertContains(response, '"image": "http://testserver/media/site/hero')

    def test_json_ld_schema_is_valid_json_with_and_without_hero_image(self):
        import json
        import re
        import tempfile

        def extract_json_ld(response):
            match = re.search(
                r'<script type="application/ld\+json">\s*(.*?)\s*</script>',
                response.content.decode(),
                re.DOTALL,
            )
            return json.loads(match.group(1))

        data = extract_json_ld(self.client.get(reverse("catalog:landing")))
        self.assertNotIn("image", data)

        with tempfile.TemporaryDirectory() as tmp_media:
            with override_settings(MEDIA_ROOT=tmp_media):
                config = SiteConfig.objects.first()
                config.hero_imagen = SimpleUploadedFile(
                    "hero.gif", TINY_GIF, content_type="image/gif"
                )
                config.save()
                data = extract_json_ld(self.client.get(reverse("catalog:landing")))
                self.assertIn("media/site/hero", data["image"])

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


class ProductionSecuritySettingsTest(TestCase):
    def test_ssl_redirect_and_hsts_enabled_when_debug_is_false(self):
        import importlib
        import os
        from unittest import mock

        from norcargueros import settings as settings_module

        with mock.patch.dict(os.environ, {"DJANGO_DEBUG": "False"}):
            importlib.reload(settings_module)
            try:
                self.assertTrue(settings_module.SECURE_SSL_REDIRECT)
                self.assertGreaterEqual(settings_module.SECURE_HSTS_SECONDS, 3600)
                self.assertTrue(settings_module.SECURE_HSTS_INCLUDE_SUBDOMAINS)
            finally:
                importlib.reload(settings_module)

    def test_ssl_redirect_and_hsts_disabled_in_debug(self):
        import importlib
        import os
        from unittest import mock

        from norcargueros import settings as settings_module

        with mock.patch.dict(os.environ, {"DJANGO_DEBUG": "True"}):
            importlib.reload(settings_module)
            try:
                self.assertFalse(settings_module.SECURE_SSL_REDIRECT)
                self.assertEqual(settings_module.SECURE_HSTS_SECONDS, 0)
            finally:
                importlib.reload(settings_module)


class SecureMiddlewareBehaviorTest(TestCase):
    @override_settings(SECURE_SSL_REDIRECT=True)
    def test_insecure_request_redirects_to_https(self):
        response = self.client.get(reverse("catalog:landing"), secure=False)
        self.assertRedirects(
            response, "https://testserver/", status_code=301, fetch_redirect_response=False
        )

    @override_settings(SECURE_HSTS_SECONDS=31536000, SECURE_HSTS_INCLUDE_SUBDOMAINS=True)
    def test_secure_response_sends_hsts_header(self):
        response = self.client.get(reverse("catalog:landing"), secure=True)
        self.assertEqual(
            response.headers["Strict-Transport-Security"],
            "max-age=31536000; includeSubDomains",
        )


class OpenGraphImageTest(TestCase):
    def test_og_image_absent_when_no_hero_image_uploaded(self):
        response = self.client.get(reverse("catalog:landing"))
        self.assertNotContains(response, 'property="og:image"')
        self.assertNotContains(response, 'name="twitter:image"')

    def test_og_image_present_as_absolute_url_when_hero_image_uploaded(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp_media:
            with override_settings(MEDIA_ROOT=tmp_media):
                config = SiteConfig.objects.first()
                config.hero_imagen = SimpleUploadedFile(
                    "hero.gif", TINY_GIF, content_type="image/gif"
                )
                config.save()
                response = self.client.get(reverse("catalog:landing"))
                self.assertContains(
                    response, 'property="og:image" content="http://testserver/media/site/hero'
                )
                self.assertContains(
                    response, 'name="twitter:image" content="http://testserver/media/site/hero'
                )


class SeoFilesTest(TestCase):
    def test_robots_txt_allows_all_and_references_sitemap(self):
        response = self.client.get("/robots.txt")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "text/plain")
        self.assertContains(response, "Allow: /")
        self.assertContains(response, "Sitemap: http://testserver/sitemap.xml")

    def test_sitemap_xml_lists_the_homepage(self):
        response = self.client.get("/sitemap.xml")
        self.assertEqual(response.status_code, 200)
        self.assertIn("xml", response["Content-Type"])
        self.assertContains(response, "<loc>http://testserver/</loc>")

    def test_llms_txt_describes_the_business(self):
        response = self.client.get("/llms.txt")
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/markdown", response["Content-Type"])
        self.assertContains(response, "# Norcargueros")
        self.assertContains(response, "Cúcuta")
        self.assertContains(response, "573133053895")


class FaviconTest(TestCase):
    def test_favicon_link_present_in_head(self):
        response = self.client.get(reverse("catalog:landing"))
        self.assertContains(
            response, '<link rel="icon" type="image/svg+xml" href="/static/img/favicon.svg">'
        )


class FontPreconnectTest(TestCase):
    def test_preconnects_to_the_font_file_host_not_just_the_css_host(self):
        response = self.client.get(reverse("catalog:landing"))
        self.assertContains(
            response, '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        )
