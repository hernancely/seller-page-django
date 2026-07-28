from django.test import TestCase

from catalog.models import CategoriaRepuesto, Motocarro, Repuesto, Spec


class MotocarroModelTest(TestCase):
    def test_imagen_url_falls_back_to_picsum_when_no_image(self):
        m = Motocarro.objects.create(nombre="MTC 200", slug="mtc-200", descripcion="x")
        self.assertEqual(m.imagen_url, "https://picsum.photos/seed/mtc-200/640/440")

    def test_specs_are_ordered_by_orden(self):
        m = Motocarro.objects.create(nombre="MTC 200", slug="mtc-200", descripcion="x")
        Spec.objects.create(motocarro=m, label="Tanque", value="12 L", orden=2)
        Spec.objects.create(motocarro=m, label="Motor", value="200cc", orden=1)
        self.assertEqual(list(m.specs.values_list("label", flat=True)), ["Motor", "Tanque"])


class RepuestoModelTest(TestCase):
    def test_imagen_url_falls_back_to_picsum_when_no_image(self):
        categoria = CategoriaRepuesto.objects.create(nombre="Motor", slug="motor")
        r = Repuesto.objects.create(nombre="Pistones", slug="pistones", descripcion="x", categoria=categoria)
        self.assertEqual(r.imagen_url, "https://picsum.photos/seed/pistones/400/320")
