# Landing Norcargueros (Django + htmx + Flowbite) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Recreate the `Norcargueros.dc.html` prototype as a Django + htmx + Flowbite landing page using Atomic Design templates, backed by a `catalog` app with editable content (Django admin) and an htmx-powered parts filter.

**Architecture:** Single Django project (`norcargueros`) with one app (`catalog`) holding the data model, views, and admin. All presentation lives in `templates/{atoms,molecules,organisms,pages}` per Atomic Design. Tailwind CSS v4 is compiled by a pnpm-driven build (`static/src/input.css` → `static/css/style.css`) using CSS-first `@theme` tokens matching the prototype's `oklch()` design tokens; Flowbite is a Tailwind plugin used only for utility classes. htmx is vendored as a static file and is the only source of dynamic interactivity (parts-by-category filter). The mobile nav menu is pure CSS (checkbox hack), matching the "no custom JS outside htmx" constraint.

**Tech Stack:** Python 3.14.6, Django (latest via pip), SQLite (dev), Pillow (ImageField), Node v26.5.0 + pnpm 11.10.0, Tailwind CSS v4 (`tailwindcss` + `@tailwindcss/cli`), Flowbite (Tailwind plugin only), htmx.org (vendored static file).

## Global Constraints

- Design tokens (colors, fonts, spacing) come verbatim from `README.md` → **Design Tokens** section and `Norcargueros.dc.html`. Do not approximate `oklch()` values.
- WhatsApp number is `573133895` → **exact** links: `https://wa.me/573133053895` with the per-section `text=` query param copied verbatim from `Norcargueros.dc.html`.
- Single responsive breakpoint: **860px**. In the original prototype, `.nc-nav`, `.nc-cta`, `.nc-burger` toggle `display`, and `.nc-hero`/`.nc-grid3`/`.nc-grid4`/`.nc-split` change `grid-template-columns` at this breakpoint — **nothing else** is responsive (no font-size or padding overrides at other breakpoints). Do not invent extra responsive behavior.
- Tailwind v4 content scanning (`@source`) works by scanning the **raw text** of template files for class-like tokens — it does not execute Django template logic. **Never build a Tailwind class by interpolating a Django variable into an arbitrary-value bracket** (e.g. `class="w-[{{ var }}]"` will NOT work — the literal string `w-[{{ var }}]` is not a valid class and nothing gets generated). Instead:
  - For classes that vary by a fixed set of options, use `{% if %}/{% elif %}/{% else %}` with **fully literal** class strings in each branch (both branches' text is visible to the scanner regardless of which one renders).
  - For classes that vary per include call (e.g. an image placeholder's height), pass the **entire literal class token** as an `{% include %} with` argument (e.g. `with height_class="h-[420px]"`) — the literal string still appears as raw text in the calling template, so the scanner finds it.
- Per the approved spec (`docs/superpowers/specs/2026-07-28-landing-django-htmx-flowbite-design.md`): **no contact form** (Contacto section is info + WhatsApp CTA + map only, exactly as in the prototype), repuestos **does** get category filter pills via htmx, images use Lorem Picsum seeded by slug, beneficios de financiación are static (not modeled in DB).
- No custom `.js` files. The only scripted behavior is: (1) htmx attributes for the parts filter, and (2) a one-line `hx-on:click` on mobile nav links to uncheck the menu toggle (still an htmx attribute, not a separate script).
- All commands below assume the working directory is the repo root (`C:\Users\CELY CALDERON\Documents\Norcargueros`) and use the project-local virtualenv at `.venv` (never the system Python).

---

### Task 1: Django project scaffold

**Files:**
- Create: `manage.py`, `norcargueros/settings.py`, `norcargueros/urls.py`, `norcargueros/wsgi.py`, `norcargueros/asgi.py`, `norcargueros/__init__.py` (via `startproject`)
- Create: `.gitignore`
- Create: `requirements.txt`

**Interfaces:**
- Produces: a runnable Django project rooted at the repo root, with `TEMPLATES[0]['DIRS'] = [BASE_DIR / "templates"]`, `STATICFILES_DIRS = [BASE_DIR / "static"]`, `MEDIA_URL`/`MEDIA_ROOT` configured, `LANGUAGE_CODE = "es-co"`, `TIME_ZONE = "America/Bogota"`. Later tasks add `"catalog"` to `INSTALLED_APPS` and wire `catalog.urls`.

- [ ] **Step 1: Create the virtualenv and install Django + Pillow**

```bash
python -m venv .venv
.venv/Scripts/python.exe -m pip install --upgrade pip
.venv/Scripts/python.exe -m pip install django pillow
```

- [ ] **Step 2: Scaffold the project and app**

```bash
.venv/Scripts/python.exe -m django startproject norcargueros .
.venv/Scripts/python.exe manage.py startapp catalog
```

- [ ] **Step 3: Edit `norcargueros/settings.py`**

Add `"catalog"` to `INSTALLED_APPS`, point `TEMPLATES[0]["DIRS"]` at the project-level `templates/` folder, add `STATICFILES_DIRS`, add media settings, and set the locale/timezone:

```python
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "catalog",
]

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

LANGUAGE_CODE = "es-co"
TIME_ZONE = "America/Bogota"

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"
```

- [ ] **Step 4: Wire `norcargueros/urls.py`**

```python
from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("catalog.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

- [ ] **Step 5: Create a minimal `catalog/urls.py` so `check` passes**

```python
from django.urls import path

app_name = "catalog"

urlpatterns = []
```

- [ ] **Step 6: Write `.gitignore`**

```
.venv/
__pycache__/
*.pyc
db.sqlite3
node_modules/
static/css/style.css
media/
.DS_Store
```

- [ ] **Step 7: Verify the project boots**

Run: `.venv/Scripts/python.exe manage.py check`
Expected: `System check identified no issues (0 silenced).`

Run: `.venv/Scripts/python.exe manage.py migrate`
Expected: migrations for `admin`, `auth`, `contenttypes`, `sessions` apply cleanly, creating `db.sqlite3`.

- [ ] **Step 8: Freeze dependencies and commit**

```bash
.venv/Scripts/python.exe -m pip freeze > requirements.txt
git add manage.py norcargueros catalog/urls.py catalog/__init__.py catalog/apps.py .gitignore requirements.txt
git commit -m "Scaffold Django project and catalog app"
```

---

### Task 2: Tailwind v4 + Flowbite + htmx build pipeline

**Files:**
- Create: `package.json`, `pnpm-lock.yaml`
- Create: `static/src/input.css`
- Create: `static/js/htmx.min.js` (vendored, committed to git)

**Interfaces:**
- Produces: `pnpm run build` compiles `static/src/input.css` → `static/css/style.css` (gitignored, regenerated). Every later template can use the custom color tokens (`bg-nc-orange`, `text-nc-charcoal`, etc.), the `font-display`/`font-body` font tokens, and the `nc:` responsive variant (behaves as `min-width: 860px`) defined below.

- [ ] **Step 1: Init the pnpm project and install dependencies**

```bash
pnpm init
pnpm add -D tailwindcss @tailwindcss/cli
pnpm add flowbite htmx.org
```

- [ ] **Step 2: Set build scripts in `package.json`**

Edit the generated `package.json` so `"scripts"` is:

```json
{
  "scripts": {
    "build": "tailwindcss -i ./static/src/input.css -o ./static/css/style.css --minify",
    "dev": "tailwindcss -i ./static/src/input.css -o ./static/css/style.css --watch"
  }
}
```

- [ ] **Step 3: Create `static/src/input.css` with the full design-token theme**

```css
@import "tailwindcss";
@plugin "flowbite/plugin";
@source "../../templates";
@source "../../node_modules/flowbite";

@theme {
  --breakpoint-nc: 860px;

  --color-nc-orange: oklch(0.68 0.19 45);
  --color-nc-orange-dark: oklch(0.58 0.19 45);
  --color-nc-orange-darker: oklch(0.4 0.15 45);
  --color-nc-orange-eyebrow-onbrand: oklch(0.2 0.05 45);
  --color-nc-orange-text-onbrand: oklch(0.24 0.05 45);

  --color-nc-charcoal: oklch(0.16 0.01 40);
  --color-nc-charcoal-darker: oklch(0.12 0.008 40);

  --color-nc-bg: oklch(0.98 0.006 70);
  --color-nc-bg-alt: oklch(0.96 0.008 70);
  --color-nc-badge-bg: oklch(0.96 0.03 70);

  --color-nc-text: oklch(0.19 0.01 50);
  --color-nc-text-soft: oklch(0.4 0.01 50);
  --color-nc-text-softer: oklch(0.5 0.01 50);

  --color-nc-border: oklch(0.9 0.006 70);
  --color-nc-border-alt: oklch(0.92 0.006 70);

  --color-nc-ondark: #e8e6e2;
  --color-nc-ondark-soft: #c8c5c0;
  --color-nc-outline-border: #565349;
  --color-nc-footer-text: #8a877f;

  --color-nc-link: oklch(0.55 0.18 45);
  --color-nc-link-hover: oklch(0.45 0.18 45);

  --font-display: "Barlow Condensed", sans-serif;
  --font-body: "Barlow", Helvetica, sans-serif;
}
```

- [ ] **Step 4: Vendor htmx as a static file**

```bash
mkdir -p static/js
cp node_modules/htmx.org/dist/htmx.min.js static/js/htmx.min.js
```

- [ ] **Step 5: Verify the build runs**

Run: `pnpm run build`
Expected: exits 0 and creates `static/css/style.css` (non-empty; contains Tailwind's preflight reset, e.g. the string `box-sizing`).

- [ ] **Step 6: Commit**

```bash
git add package.json pnpm-lock.yaml static/src/input.css static/js/htmx.min.js
git commit -m "Add Tailwind v4 + Flowbite + htmx build pipeline"
```

---

### Task 3: Catalog models

**Files:**
- Modify: `catalog/models.py`
- Modify: `catalog/tests.py` (replace the empty default with real tests)
- Create: `catalog/migrations/0001_initial.py` (via `makemigrations`)

**Interfaces:**
- Consumes: nothing (first app-level task).
- Produces: `Motocarro` (fields: `nombre`, `slug`, `descripcion`, `tags` (list), `imagen`, `orden`; property `imagen_url`; related `specs`), `Spec` (fields: `motocarro` FK, `label`, `value`, `orden`), `CategoriaRepuesto` (fields: `nombre`, `slug`), `Repuesto` (fields: `nombre`, `slug`, `descripcion`, `categoria` FK, `imagen`, `orden`; property `imagen_url`). These are consumed by the data migration (Task 4), admin (Task 5), and views (Tasks 6–10).

- [ ] **Step 1: Write the failing tests in `catalog/tests.py`**

```python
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
```

- [ ] **Step 2: Run tests to confirm they fail (no models yet)**

Run: `.venv/Scripts/python.exe manage.py test catalog`
Expected: `ImportError` / `ModuleNotFoundError` — `catalog.models` has no `Motocarro`.

- [ ] **Step 3: Write `catalog/models.py`**

```python
from django.db import models


class Motocarro(models.Model):
    nombre = models.CharField(max_length=50)
    slug = models.SlugField(unique=True)
    descripcion = models.TextField()
    tags = models.JSONField(default=list, blank=True)
    imagen = models.ImageField(upload_to="motocarros/", null=True, blank=True)
    orden = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["orden"]

    def __str__(self):
        return self.nombre

    @property
    def imagen_url(self):
        if self.imagen:
            return self.imagen.url
        return f"https://picsum.photos/seed/{self.slug}/640/440"


class Spec(models.Model):
    motocarro = models.ForeignKey(Motocarro, related_name="specs", on_delete=models.CASCADE)
    label = models.CharField(max_length=40)
    value = models.CharField(max_length=40)
    orden = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["orden"]

    def __str__(self):
        return f"{self.motocarro.nombre} - {self.label}"


class CategoriaRepuesto(models.Model):
    nombre = models.CharField(max_length=50)
    slug = models.SlugField(unique=True)

    def __str__(self):
        return self.nombre


class Repuesto(models.Model):
    nombre = models.CharField(max_length=60)
    slug = models.SlugField(unique=True)
    descripcion = models.CharField(max_length=120)
    categoria = models.ForeignKey(
        CategoriaRepuesto, on_delete=models.SET_NULL, null=True, related_name="repuestos"
    )
    imagen = models.ImageField(upload_to="repuestos/", null=True, blank=True)
    orden = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["orden"]

    def __str__(self):
        return self.nombre

    @property
    def imagen_url(self):
        if self.imagen:
            return self.imagen.url
        return f"https://picsum.photos/seed/{self.slug}/400/320"
```

- [ ] **Step 4: Make migrations**

Run: `.venv/Scripts/python.exe manage.py makemigrations catalog`
Expected: creates `catalog/migrations/0001_initial.py` with the four models.

- [ ] **Step 5: Run tests to confirm they pass**

Run: `.venv/Scripts/python.exe manage.py test catalog`
Expected: `OK` (3 tests).

- [ ] **Step 6: Refresh requirements and commit**

```bash
.venv/Scripts/python.exe -m pip freeze > requirements.txt
git add catalog/models.py catalog/tests.py catalog/migrations requirements.txt
git commit -m "Add catalog models: Motocarro, Spec, CategoriaRepuesto, Repuesto"
```

---

### Task 4: Seed initial content (data migration)

**Files:**
- Create: `catalog/migrations/0002_seed_initial_content.py`
- Modify: `catalog/tests.py` (append `SeedDataTest`)

**Interfaces:**
- Consumes: `Motocarro`, `Spec`, `CategoriaRepuesto`, `Repuesto` (Task 3), via `apps.get_model` (historical models, migration-safe).
- Produces: on `migrate`, the database contains 3 `Motocarro` rows (`mtc-200`, `mtc-250`, `mtc-300`, each with 5 `Spec` rows) and 4 `CategoriaRepuesto`/`Repuesto` pairs (`motor`, `frenos-y-suspension`, `electricos`, `carroceria-y-cabinas`). Consumed by views in Tasks 6–10 and by the manual verification in Task 12.

- [ ] **Step 1: Append the failing tests to `catalog/tests.py`**

```python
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
```

- [ ] **Step 2: Run tests to confirm they fail**

Run: `.venv/Scripts/python.exe manage.py test catalog.tests.SeedDataTest`
Expected: `AssertionError: 0 != 3` (no data yet).

- [ ] **Step 3: Write `catalog/migrations/0002_seed_initial_content.py`**

```python
from django.db import migrations

MOTOCARROS = [
    {
        "nombre": "MTC 200",
        "slug": "mtc-200",
        "descripcion": "Ideal para carga liviana y trayectos urbanos, bajo consumo de combustible.",
        "tags": ["Carga liviana", "Urbano"],
        "orden": 0,
        "specs": [
            ("Motor", "200cc"),
            ("Carga máxima", "600 kg"),
            ("Velocidad máx.", "65 km/h"),
            ("Caja de cambios", "5 velocidades"),
            ("Tanque", "12 L"),
        ],
    },
    {
        "nombre": "MTC 250",
        "slug": "mtc-250",
        "descripcion": "Equilibrio entre potencia y economía, pensado para comercio y reparto diario.",
        "tags": ["Comercio", "Reparto"],
        "orden": 1,
        "specs": [
            ("Motor", "250cc"),
            ("Carga máxima", "800 kg"),
            ("Velocidad máx.", "70 km/h"),
            ("Caja de cambios", "5 velocidades"),
            ("Tanque", "13 L"),
        ],
    },
    {
        "nombre": "MTC 300",
        "slug": "mtc-300",
        "descripcion": "Máxima potencia y resistencia para trabajo pesado en zona rural o urbana.",
        "tags": ["Trabajo pesado", "Rural"],
        "orden": 2,
        "specs": [
            ("Motor", "300cc"),
            ("Carga máxima", "1000 kg"),
            ("Velocidad máx.", "75 km/h"),
            ("Caja de cambios", "5 velocidades"),
            ("Tanque", "15 L"),
        ],
    },
]

CATEGORIAS_REPUESTOS = [
    ("Motor", "motor", "Pistones, cilindros, empaques y más"),
    ("Frenos y suspensión", "frenos-y-suspension", "Pastillas, discos, amortiguadores"),
    ("Eléctricos", "electricos", "Baterías, luces, arranque"),
    ("Carrocería y cabinas", "carroceria-y-cabinas", "Latonería, vidrios, estructura"),
]


def seed_data(apps, schema_editor):
    Motocarro = apps.get_model("catalog", "Motocarro")
    Spec = apps.get_model("catalog", "Spec")
    CategoriaRepuesto = apps.get_model("catalog", "CategoriaRepuesto")
    Repuesto = apps.get_model("catalog", "Repuesto")

    for data in MOTOCARROS:
        motocarro = Motocarro.objects.create(
            nombre=data["nombre"],
            slug=data["slug"],
            descripcion=data["descripcion"],
            tags=data["tags"],
            orden=data["orden"],
        )
        for i, (label, value) in enumerate(data["specs"]):
            Spec.objects.create(motocarro=motocarro, label=label, value=value, orden=i)

    for orden, (nombre, slug, desc) in enumerate(CATEGORIAS_REPUESTOS):
        categoria = CategoriaRepuesto.objects.create(nombre=nombre, slug=slug)
        Repuesto.objects.create(
            nombre=nombre, slug=slug, descripcion=desc, categoria=categoria, orden=orden
        )


def remove_data(apps, schema_editor):
    apps.get_model("catalog", "Motocarro").objects.all().delete()
    apps.get_model("catalog", "CategoriaRepuesto").objects.all().delete()


class Migration(migrations.Migration):
    dependencies = [("catalog", "0001_initial")]
    operations = [migrations.RunPython(seed_data, remove_data)]
```

- [ ] **Step 4: Apply the migration and run tests**

Run: `.venv/Scripts/python.exe manage.py migrate catalog`
Run: `.venv/Scripts/python.exe manage.py test catalog.tests.SeedDataTest`
Expected: `OK` (2 tests). Django's test runner re-applies all migrations (including data migrations) against the test database, so this also validates the migration in isolation.

- [ ] **Step 5: Commit**

```bash
git add catalog/migrations/0002_seed_initial_content.py catalog/tests.py
git commit -m "Seed initial motocarros, categorias and repuestos content"
```

---

### Task 5: Django admin

**Files:**
- Modify: `catalog/admin.py`
- Modify: `catalog/tests.py` (append `AdminRegistrationTest`)

**Interfaces:**
- Consumes: `Motocarro`, `Spec`, `CategoriaRepuesto`, `Repuesto` (Task 3).
- Produces: content-editable models in `/admin/`, so the client can later replace placeholder text/images without a code change. No later task depends on this programmatically.

- [ ] **Step 1: Append the failing tests to `catalog/tests.py`**

```python
from django.contrib import admin
from django.contrib.auth import get_user_model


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
```

Add `Motocarro, Spec, CategoriaRepuesto, Repuesto` to the existing import line at the top of `catalog/tests.py` if not already imported (it is, from Task 3).

- [ ] **Step 2: Run tests to confirm they fail**

Run: `.venv/Scripts/python.exe manage.py test catalog.tests.AdminRegistrationTest`
Expected: `AssertionError` — models not registered.

- [ ] **Step 3: Write `catalog/admin.py`**

```python
from django.contrib import admin

from .models import CategoriaRepuesto, Motocarro, Repuesto, Spec


class SpecInline(admin.TabularInline):
    model = Spec
    extra = 1


@admin.register(Motocarro)
class MotocarroAdmin(admin.ModelAdmin):
    list_display = ("nombre", "slug", "orden")
    prepopulated_fields = {"slug": ("nombre",)}
    inlines = [SpecInline]


@admin.register(CategoriaRepuesto)
class CategoriaRepuestoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "slug")
    prepopulated_fields = {"slug": ("nombre",)}


@admin.register(Repuesto)
class RepuestoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "categoria", "orden")
    prepopulated_fields = {"slug": ("nombre",)}
    list_filter = ("categoria",)
```

- [ ] **Step 4: Run tests to confirm they pass**

Run: `.venv/Scripts/python.exe manage.py test catalog.tests.AdminRegistrationTest`
Expected: `OK` (2 tests).

- [ ] **Step 5: Commit**

```bash
git add catalog/admin.py catalog/tests.py
git commit -m "Register catalog models in Django admin"
```

---

### Task 6: Base template, atoms, header/footer, landing skeleton

**Files:**
- Create: `templates/templates/base.html`
- Create: `templates/atoms/logo.html`, `templates/atoms/button.html`, `templates/atoms/badge.html`, `templates/atoms/icon_dot.html`, `templates/atoms/image_placeholder.html`
- Create: `templates/molecules/nav_link.html`
- Create: `templates/organisms/header_nav.html`, `templates/organisms/footer.html`
- Create: `templates/pages/landing.html`
- Modify: `catalog/views.py` (add `LandingView`)
- Modify: `catalog/urls.py` (add the `landing` route)
- Modify: `catalog/tests.py` (append `LandingViewTest`)

**Interfaces:**
- Consumes: none from earlier template tasks (this is the first template task).
- Produces:
  - `atoms/button.html` — args `href`, `label`, `variant` (`"primary"` default / `"outline"` / `"dark"`). Used by Tasks 7, 9, 10.
  - `atoms/badge.html` — arg `label`. Used by Task 8.
  - `atoms/icon_dot.html` — no args. Used by Task 10.
  - `atoms/image_placeholder.html` — args `height_class` (full literal Tailwind class, e.g. `"h-[420px]"`), `label`, optional `radius_class` (defaults to `"rounded-lg"`). Used by Tasks 7, 10.
  - `molecules/nav_link.html` — args `href`, `label`, optional `mobile` (bool). Used by Task 6 itself (header_nav).
  - `LandingView` (`catalog/views.py`, `TemplateView`, `template_name="pages/landing.html"`) reachable at `catalog:landing`. Tasks 7–11 extend its `get_context_data`.

- [ ] **Step 1: Write the failing test in `catalog/tests.py`**

```python
from django.urls import reverse


class LandingViewTest(TestCase):
    def test_landing_page_returns_200(self):
        response = self.client.get(reverse("catalog:landing"))
        self.assertEqual(response.status_code, 200)

    def test_landing_page_shows_brand_and_whatsapp(self):
        response = self.client.get(reverse("catalog:landing"))
        self.assertContains(response, "NORCARGUEROS")
        self.assertContains(response, "https://wa.me/573133053895")
```

- [ ] **Step 2: Run tests to confirm they fail**

Run: `.venv/Scripts/python.exe manage.py test catalog.tests.LandingViewTest`
Expected: `NoReverseMatch` — `catalog:landing` doesn't exist yet.

- [ ] **Step 3: Write `catalog/views.py`**

```python
from django.views.generic import TemplateView


class LandingView(TemplateView):
    template_name = "pages/landing.html"
```

- [ ] **Step 4: Write `catalog/urls.py`**

```python
from django.urls import path

from . import views

app_name = "catalog"

urlpatterns = [
    path("", views.LandingView.as_view(), name="landing"),
]
```

- [ ] **Step 5: Write `templates/templates/base.html`**

```html
{% load static %}
<!DOCTYPE html>
<html lang="es-CO">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% block title %}Norcargueros{% endblock %}</title>
  {% block meta %}{% endblock %}
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700;800&family=Barlow:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{% static 'css/style.css' %}">
  {% block structured_data %}{% endblock %}
</head>
<body class="m-0 bg-nc-bg text-nc-text font-body selection:bg-nc-orange/30">
  {% block content %}{% endblock %}
  <script src="{% static 'js/htmx.min.js' %}"></script>
</body>
</html>
```

- [ ] **Step 6: Write the atoms**

`templates/atoms/logo.html`:

```html
{% if compact %}
<div class="flex items-center gap-2.5">
  <div class="w-[10px] h-5 bg-nc-orange"></div>
  <div class="font-display font-extrabold text-[19px] text-white">NORCARGUEROS</div>
</div>
{% else %}
<div class="flex items-center gap-2.5">
  <div class="w-3.5 h-7 bg-nc-orange"></div>
  <div class="font-display font-extrabold text-[26px] tracking-[0.5px] text-white">NORCARGUEROS</div>
</div>
{% endif %}
```

`templates/atoms/button.html`:

```html
{% if variant == "outline" %}
<a href="{{ href }}" class="inline-block border-2 border-nc-outline-border text-white font-bold text-[17px] px-[30px] py-[14px] rounded">{{ label }}</a>
{% elif variant == "dark" %}
<a href="{{ href }}" class="inline-block bg-nc-charcoal text-white font-bold text-base px-8 py-4 rounded">{{ label }}</a>
{% else %}
<a href="{{ href }}" class="inline-block bg-nc-orange text-nc-charcoal font-bold text-[17px] px-8 py-4 rounded">{{ label }}</a>
{% endif %}
```

`templates/atoms/badge.html`:

```html
<span class="bg-nc-badge-bg text-nc-orange-darker text-[13px] font-semibold px-3 py-[5px] rounded-[20px]">{{ label }}</span>
```

`templates/atoms/icon_dot.html`:

```html
<div class="w-[10px] h-[10px] rounded-full bg-nc-orange shrink-0"></div>
```

`templates/atoms/image_placeholder.html`:

```html
<div class="{{ height_class }} w-full {{ radius_class|default:"rounded-lg" }} bg-nc-border flex items-center justify-center text-nc-text-soft text-sm">{{ label }}</div>
```

- [ ] **Step 7: Write `templates/molecules/nav_link.html`**

```html
{% if mobile %}
<a href="{{ href }}" hx-on:click="document.getElementById('nc-menu-toggle').checked=false" class="text-nc-ondark text-[18px] font-semibold">{{ label }}</a>
{% else %}
<a href="{{ href }}" class="text-nc-ondark text-base font-semibold">{{ label }}</a>
{% endif %}
```

- [ ] **Step 8: Write `templates/organisms/header_nav.html`**

```html
<header class="sticky top-0 z-50 bg-nc-charcoal flex items-center justify-between px-8 py-4 shadow-[0_2px_12px_rgba(0,0,0,0.25)]">
  {% include "atoms/logo.html" %}
  <nav class="hidden nc:flex gap-8 items-center">
    {% include "molecules/nav_link.html" with href="#motocarros" label="Motocarros" %}
    {% include "molecules/nav_link.html" with href="#repuestos" label="Repuestos" %}
    {% include "molecules/nav_link.html" with href="#financiacion" label="Financiación" %}
    {% include "molecules/nav_link.html" with href="#nosotros" label="Nosotros" %}
    {% include "molecules/nav_link.html" with href="#contacto" label="Contacto" %}
  </nav>
  <div class="flex items-center gap-4">
    <a href="https://wa.me/573133053895?text=Hola%2C%20quiero%20informaci%C3%B3n%20sobre%20motocarros" class="hidden nc:inline-block bg-nc-orange text-nc-charcoal font-bold text-[15px] px-5 py-2.5 rounded whitespace-nowrap">WhatsApp</a>
    <label for="nc-menu-toggle" class="nc:hidden flex flex-col gap-1.5 p-2 cursor-pointer">
      <span class="w-[26px] h-[3px] bg-white"></span>
      <span class="w-[26px] h-[3px] bg-white"></span>
      <span class="w-[26px] h-[3px] bg-white"></span>
    </label>
  </div>
</header>
<input type="checkbox" id="nc-menu-toggle" class="hidden peer">
<div class="hidden peer-checked:flex nc:!hidden flex-col bg-nc-charcoal px-8 pt-2 pb-6 gap-[18px]">
  {% include "molecules/nav_link.html" with href="#motocarros" label="Motocarros" mobile=True %}
  {% include "molecules/nav_link.html" with href="#repuestos" label="Repuestos" mobile=True %}
  {% include "molecules/nav_link.html" with href="#financiacion" label="Financiación" mobile=True %}
  {% include "molecules/nav_link.html" with href="#nosotros" label="Nosotros" mobile=True %}
  {% include "molecules/nav_link.html" with href="#contacto" label="Contacto" mobile=True %}
  <a href="https://wa.me/573133053895" hx-on:click="document.getElementById('nc-menu-toggle').checked=false" class="text-nc-orange text-[18px] font-bold">Escríbenos por WhatsApp →</a>
</div>
```

- [ ] **Step 9: Write `templates/organisms/footer.html`**

```html
<footer class="bg-nc-charcoal-darker px-12 py-10 flex justify-between items-center flex-wrap gap-4">
  {% include "atoms/logo.html" with compact=True %}
  <div class="text-nc-footer-text text-sm">© 2026 Norcargueros · Cúcuta, Colombia</div>
</footer>
```

- [ ] **Step 10: Write `templates/pages/landing.html` (skeleton — remaining sections added in later tasks)**

```html
{% extends "templates/base.html" %}
{% block title %}Norcargueros | Motocarros y Repuestos en Cúcuta, Norte de Santander{% endblock %}
{% block content %}
<div class="w-full overflow-x-clip">
  {% include "organisms/header_nav.html" %}
  {% include "organisms/footer.html" %}
</div>
{% endblock %}
```

- [ ] **Step 11: Build CSS and run tests**

```bash
pnpm run build
.venv/Scripts/python.exe manage.py test catalog.tests.LandingViewTest
```

Expected: `pnpm run build` exits 0 and `static/css/style.css` now contains generated utilities like `.bg-nc-charcoal` (confirms `@source "../../templates"` is picking up the new templates). Tests: `OK` (2 tests).

- [ ] **Step 12: Commit**

```bash
git add templates catalog/views.py catalog/urls.py catalog/tests.py
git commit -m "Add base template, atoms, header/footer, and landing skeleton"
```

---

### Task 7: Hero section

**Files:**
- Create: `templates/organisms/hero.html`
- Modify: `templates/pages/landing.html` (include hero between header and footer)
- Modify: `catalog/tests.py` (append hero assertions to `LandingViewTest`)

**Interfaces:**
- Consumes: `atoms/button.html` (Task 6, `variant="primary"`/`"outline"`).
- Produces: nothing new consumed by later tasks (self-contained visual section).

- [ ] **Step 1: Append the failing test to `LandingViewTest` in `catalog/tests.py`**

```python
    def test_hero_shows_headline_and_ctas(self):
        response = self.client.get(reverse("catalog:landing"))
        self.assertContains(response, "FUERZA PARA")
        self.assertContains(response, "TU NEGOCIO")
        self.assertContains(response, "Cotizar por WhatsApp")
```

- [ ] **Step 2: Run test to confirm it fails**

Run: `.venv/Scripts/python.exe manage.py test catalog.tests.LandingViewTest.test_hero_shows_headline_and_ctas`
Expected: `AssertionError` — hero markup not rendered yet.

- [ ] **Step 3: Write `templates/organisms/hero.html`**

```html
<section class="grid grid-cols-1 nc:grid-cols-[1.1fr_1fr] gap-10 items-center bg-nc-charcoal px-12 py-20 min-h-[560px]">
  <div>
    <div class="text-nc-orange font-bold text-[18px] tracking-[2px] uppercase mb-4">Motocarros y repuestos</div>
    <h1 class="font-display font-extrabold text-[64px] leading-[1.02] text-white mb-6">FUERZA PARA<br>TU NEGOCIO</h1>
    <p class="text-nc-ondark-soft text-[19px] leading-[1.6] max-w-[520px] mb-9">Motocarros de trabajo resistentes y repuestos originales en Cúcuta. Vendemos, financiamos y respaldamos cada Norcarguero que sale de nuestro punto.</p>
    <div class="flex gap-4 flex-wrap">
      {% include "atoms/button.html" with href="#motocarros" label="Ver motocarros" variant="primary" %}
      {% include "atoms/button.html" with href="https://wa.me/573133053895?text=Hola%2C%20quiero%20cotizar%20un%20motocarro" label="Cotizar por WhatsApp" variant="outline" %}
    </div>
  </div>
  {% include "atoms/image_placeholder.html" with height_class="h-[420px]" label="foto de motocarro en uso" %}
</section>
```

- [ ] **Step 4: Include it in `templates/pages/landing.html`**

```html
{% extends "templates/base.html" %}
{% block title %}Norcargueros | Motocarros y Repuestos en Cúcuta, Norte de Santander{% endblock %}
{% block content %}
<div class="w-full overflow-x-clip">
  {% include "organisms/header_nav.html" %}
  {% include "organisms/hero.html" %}
  {% include "organisms/footer.html" %}
</div>
{% endblock %}
```

- [ ] **Step 5: Build CSS and run tests**

```bash
pnpm run build
.venv/Scripts/python.exe manage.py test catalog.tests.LandingViewTest
```

Expected: `OK` (3 tests).

- [ ] **Step 6: Commit**

```bash
git add templates/organisms/hero.html templates/pages/landing.html catalog/tests.py
git commit -m "Add hero section"
```

---

### Task 8: Models grid + fichas técnicas

**Files:**
- Create: `templates/molecules/model_card.html`, `templates/molecules/spec_row.html`, `templates/molecules/section_heading.html`
- Create: `templates/organisms/models_grid.html`, `templates/organisms/specs_section.html`
- Modify: `catalog/views.py` (`LandingView.get_context_data` adds `motocarros`)
- Modify: `templates/pages/landing.html`
- Modify: `catalog/tests.py`

**Interfaces:**
- Consumes: `Motocarro`/`Spec` models (Task 3), seeded data (Task 4), `atoms/badge.html` (Task 6).
- Produces:
  - `molecules/section_heading.html` — args `eyebrow`, `title`, optional `variant` (`""`/default centered / `"financiacion"` / `"nosotros"` / `"contacto"`). Used by Tasks 9 (default, inlined variant not needed there) and 10.
  - `LandingView.get_context_data` now includes `motocarros` (queryset, `specs` accessible via `m.specs.all`). Consumed by Task 9's and 10's context additions and by the templates.

- [ ] **Step 1: Append the failing test to `LandingViewTest` in `catalog/tests.py`**

```python
    def test_models_and_specs_render(self):
        response = self.client.get(reverse("catalog:landing"))
        self.assertContains(response, "MTC 200")
        self.assertContains(response, "MTC 250")
        self.assertContains(response, "MTC 300")
        self.assertContains(response, "600 kg")
        self.assertContains(response, "Carga liviana")
```

- [ ] **Step 2: Run test to confirm it fails**

Run: `.venv/Scripts/python.exe manage.py test catalog.tests.LandingViewTest.test_models_and_specs_render`
Expected: `AssertionError` — no `motocarros` in context yet.

- [ ] **Step 3: Modify `catalog/views.py`**

```python
from django.views.generic import TemplateView

from .models import Motocarro


class LandingView(TemplateView):
    template_name = "pages/landing.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["motocarros"] = Motocarro.objects.prefetch_related("specs")
        return context
```

- [ ] **Step 4: Write `templates/molecules/section_heading.html`**

```html
{% if variant == "financiacion" %}
<div>
  <div class="text-nc-orange-eyebrow-onbrand font-bold text-[15px] tracking-[2px] uppercase mb-3">{{ eyebrow }}</div>
  <h2 class="font-display font-extrabold text-[40px] text-nc-charcoal mb-5">{{ title }}</h2>
</div>
{% elif variant == "nosotros" %}
<div>
  <div class="text-nc-orange-dark font-bold text-[15px] tracking-[2px] uppercase mb-3">{{ eyebrow }}</div>
  <h2 class="font-display font-extrabold text-[40px] text-nc-text mb-5">{{ title }}</h2>
</div>
{% elif variant == "contacto" %}
<div>
  <div class="text-nc-orange font-bold text-[15px] tracking-[2px] uppercase mb-3">{{ eyebrow }}</div>
  <h2 class="font-display font-extrabold text-[40px] text-white mb-7">{{ title }}</h2>
</div>
{% else %}
<div class="text-center mb-14">
  <div class="text-nc-orange-dark font-bold text-[15px] tracking-[2px] uppercase mb-3">{{ eyebrow }}</div>
  <h2 class="font-display font-extrabold text-[44px] text-nc-text m-0">{{ title }}</h2>
</div>
{% endif %}
```

- [ ] **Step 5: Write `templates/molecules/model_card.html`**

```html
<div class="bg-white border border-nc-border rounded-lg overflow-hidden flex flex-col">
  <div class="h-[220px] w-full rounded-none bg-nc-border flex items-center justify-center text-nc-text-soft text-sm">Foto {{ m.nombre }}</div>
  <div class="p-6 flex flex-col gap-3 flex-1">
    <div class="font-display font-extrabold text-[28px]">{{ m.nombre }}</div>
    <div class="text-nc-text-soft text-[15px] leading-normal">{{ m.descripcion }}</div>
    <div class="flex gap-2 flex-wrap mt-1">
      {% for t in m.tags %}
      {% include "atoms/badge.html" with label=t %}
      {% endfor %}
    </div>
    <a href="#fichas" class="mt-auto pt-3 font-bold text-[15px] text-nc-link hover:text-nc-link-hover">Ver ficha técnica →</a>
  </div>
</div>
```

- [ ] **Step 6: Write `templates/organisms/models_grid.html`**

```html
<section id="motocarros" class="px-12 py-24 max-w-[1280px] mx-auto">
  {% include "molecules/section_heading.html" with eyebrow="Catálogo" title="Nuestros motocarros" %}
  <div class="grid grid-cols-1 nc:grid-cols-3 gap-8">
    {% for m in motocarros %}
    {% include "molecules/model_card.html" with m=m %}
    {% endfor %}
  </div>
</section>
```

- [ ] **Step 7: Write `templates/molecules/spec_row.html`**

```html
<div class="flex justify-between py-[10px] border-b border-nc-border-alt text-[15px]">
  <span class="text-nc-text-softer">{{ s.label }}</span>
  <span class="font-semibold">{{ s.value }}</span>
</div>
```

- [ ] **Step 8: Write `templates/organisms/specs_section.html`**

```html
<section id="fichas" class="bg-nc-bg-alt px-12 py-24">
  <div class="max-w-[1280px] mx-auto">
    {% include "molecules/section_heading.html" with eyebrow="Especificaciones" title="Fichas técnicas" %}
    <div class="grid grid-cols-1 nc:grid-cols-3 gap-8">
      {% for m in motocarros %}
      <div class="bg-white rounded-lg p-8 border-t-4 border-nc-orange">
        <div class="font-display font-extrabold text-[26px] mb-5">{{ m.nombre }}</div>
        {% for s in m.specs.all %}
        {% include "molecules/spec_row.html" with s=s %}
        {% endfor %}
      </div>
      {% endfor %}
    </div>
  </div>
</section>
```

- [ ] **Step 9: Include both in `templates/pages/landing.html`**

```html
{% extends "templates/base.html" %}
{% block title %}Norcargueros | Motocarros y Repuestos en Cúcuta, Norte de Santander{% endblock %}
{% block content %}
<div class="w-full overflow-x-clip">
  {% include "organisms/header_nav.html" %}
  {% include "organisms/hero.html" %}
  {% include "organisms/models_grid.html" %}
  {% include "organisms/specs_section.html" %}
  {% include "organisms/footer.html" %}
</div>
{% endblock %}
```

- [ ] **Step 10: Build CSS and run tests**

```bash
pnpm run build
.venv/Scripts/python.exe manage.py test catalog.tests.LandingViewTest
```

Expected: `OK` (4 tests).

- [ ] **Step 11: Commit**

```bash
git add templates catalog/views.py catalog/tests.py
git commit -m "Add models grid and fichas tecnicas sections"
```

---

### Task 9: Repuestos grid with htmx category filter

**Files:**
- Create: `templates/molecules/part_card.html`
- Create: `templates/organisms/parts_grid.html` (htmx swap target: pills + grid together), `templates/organisms/parts_section.html` (heading + `parts_grid.html` + CTA)
- Modify: `catalog/views.py` (`LandingView` adds `categorias`/`repuestos`/`categoria_activa`; add `PartsFilterView`)
- Modify: `catalog/urls.py` (add `repuestos/filtro/` route)
- Modify: `templates/pages/landing.html`
- Modify: `catalog/tests.py`

**Interfaces:**
- Consumes: `CategoriaRepuesto`/`Repuesto` models (Task 3), seeded data (Task 4), `atoms/button.html` (`variant="dark"`, Task 6).
- Produces: `PartsFilterView` at `catalog:parts_filter`, `GET ?categoria=<slug>` optional. Renders `organisms/parts_grid.html` standalone (no `base.html`). Nothing later depends on this beyond Task 12's manual check.

**Design note:** the htmx swap target (`#parts-grid`) includes the filter pills *and* the grid together — not just the grid — so that after a filter click, the newly-active pill's highlight re-renders correctly from the server (the pills live outside `base.html`'s initial render but get regenerated by `PartsFilterView` on every filter request).

- [ ] **Step 1: Append the failing tests to `catalog/tests.py`**

```python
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
```

- [ ] **Step 2: Run tests to confirm they fail**

Run: `.venv/Scripts/python.exe manage.py test catalog.tests.PartsFilterViewTest catalog.tests.LandingPartsGridTest`
Expected: `NoReverseMatch` — `catalog:parts_filter` doesn't exist yet.

- [ ] **Step 3: Modify `catalog/views.py`**

```python
from django.shortcuts import render
from django.views.generic import TemplateView, View

from .models import CategoriaRepuesto, Motocarro, Repuesto


class LandingView(TemplateView):
    template_name = "pages/landing.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["motocarros"] = Motocarro.objects.prefetch_related("specs")
        context["categorias"] = CategoriaRepuesto.objects.all()
        context["repuestos"] = Repuesto.objects.select_related("categoria")
        context["categoria_activa"] = None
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
```

- [ ] **Step 4: Modify `catalog/urls.py`**

```python
from django.urls import path

from . import views

app_name = "catalog"

urlpatterns = [
    path("", views.LandingView.as_view(), name="landing"),
    path("repuestos/filtro/", views.PartsFilterView.as_view(), name="parts_filter"),
]
```

- [ ] **Step 5: Write `templates/molecules/part_card.html`**

```html
<div class="bg-white border border-nc-border rounded-lg overflow-hidden">
  <div class="h-[160px] w-full bg-nc-border flex items-center justify-center text-nc-text-soft text-sm">Foto {{ r.nombre }}</div>
  <div class="p-4.5">
    <div class="font-bold text-[17px] mb-1">{{ r.nombre }}</div>
    <div class="text-nc-text-softer text-sm">{{ r.descripcion }}</div>
  </div>
</div>
```

- [ ] **Step 6: Write `templates/organisms/parts_grid.html`**

```html
<div id="parts-grid">
  <div class="flex gap-3 flex-wrap justify-center mb-10">
    <button type="button" hx-get="{% url 'catalog:parts_filter' %}" hx-target="#parts-grid" hx-swap="outerHTML" class="{% if not categoria_activa %}bg-nc-charcoal text-white{% else %}bg-white text-nc-charcoal border border-nc-border{% endif %} font-semibold text-sm px-5 py-2 rounded-full">Todos</button>
    {% for c in categorias %}
    <button type="button" hx-get="{% url 'catalog:parts_filter' %}?categoria={{ c.slug }}" hx-target="#parts-grid" hx-swap="outerHTML" class="{% if categoria_activa == c.slug %}bg-nc-charcoal text-white{% else %}bg-white text-nc-charcoal border border-nc-border{% endif %} font-semibold text-sm px-5 py-2 rounded-full">{{ c.nombre }}</button>
    {% endfor %}
  </div>
  <div class="grid grid-cols-2 nc:grid-cols-4 gap-6">
    {% for r in repuestos %}
    {% include "molecules/part_card.html" with r=r %}
    {% empty %}
    <p class="col-span-full text-center text-nc-text-soft">No hay repuestos en esta categoría.</p>
    {% endfor %}
  </div>
</div>
```

- [ ] **Step 7: Write `templates/organisms/parts_section.html`**

```html
<section id="repuestos" class="px-12 py-24 max-w-[1280px] mx-auto">
  <div class="text-center mb-14">
    <div class="text-nc-orange-dark font-bold text-[15px] tracking-[2px] uppercase mb-3">Repuestos</div>
    <h2 class="font-display font-extrabold text-[44px] mb-4">Repuestos originales</h2>
    <p class="text-nc-text-soft text-[17px] max-w-[560px] mx-auto">Inventario permanente para todos los modelos: motor, frenos, eléctricos y carrocería.</p>
  </div>
  {% include "organisms/parts_grid.html" with repuestos=repuestos categorias=categorias categoria_activa=categoria_activa %}
  <div class="text-center mt-10">
    {% include "atoms/button.html" with href="https://wa.me/573133053895?text=Hola%2C%20necesito%20un%20repuesto" label="Consultar disponibilidad de repuesto" variant="dark" %}
  </div>
</section>
```

- [ ] **Step 8: Include it in `templates/pages/landing.html`**

```html
{% extends "templates/base.html" %}
{% block title %}Norcargueros | Motocarros y Repuestos en Cúcuta, Norte de Santander{% endblock %}
{% block content %}
<div class="w-full overflow-x-clip">
  {% include "organisms/header_nav.html" %}
  {% include "organisms/hero.html" %}
  {% include "organisms/models_grid.html" %}
  {% include "organisms/specs_section.html" %}
  {% include "organisms/parts_section.html" %}
  {% include "organisms/footer.html" %}
</div>
{% endblock %}
```

- [ ] **Step 9: Build CSS and run tests**

```bash
pnpm run build
.venv/Scripts/python.exe manage.py test catalog
```

Expected: `OK` (all tests so far).

- [ ] **Step 10: Commit**

```bash
git add templates catalog/views.py catalog/urls.py catalog/tests.py
git commit -m "Add repuestos grid with htmx category filter"
```

---

### Task 10: Financiación, Sobre nosotros, Contacto sections

**Files:**
- Create: `templates/molecules/benefit_card.html`
- Create: `templates/organisms/financing_section.html`, `templates/organisms/about_section.html`, `templates/organisms/contact_section.html`
- Modify: `catalog/views.py` (`LandingView` adds `beneficios`)
- Modify: `templates/pages/landing.html`
- Modify: `catalog/tests.py`

**Interfaces:**
- Consumes: `molecules/section_heading.html` (`variant="financiacion"`/`"nosotros"`/`"contacto"`, Task 8), `atoms/button.html`, `atoms/icon_dot.html`, `atoms/image_placeholder.html` (Task 6).
- Produces: nothing consumed by later tasks — this completes the visible page body ahead of the SEO pass (Task 11).

- [ ] **Step 1: Append the failing tests to `LandingViewTest` in `catalog/tests.py`**

```python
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
```

- [ ] **Step 2: Run tests to confirm they fail**

Run: `.venv/Scripts/python.exe manage.py test catalog.tests.LandingViewTest.test_financing_benefits_render catalog.tests.LandingViewTest.test_about_and_contact_content`
Expected: `AssertionError` — sections not rendered yet.

- [ ] **Step 3: Modify `catalog/views.py`** — add to `LandingView.get_context_data`, right after `context["categoria_activa"] = None`:

```python
        context["beneficios"] = [
            {"titulo": "Trámite rápido", "desc": "Aprobación en pocos días hábiles"},
            {"titulo": "Cuotas flexibles", "desc": "Planes ajustados a tu flujo de caja"},
            {"titulo": "Respaldo directo", "desc": "Asesoría de Norcargueros durante todo el crédito"},
        ]
```

- [ ] **Step 4: Write `templates/molecules/benefit_card.html`**

```html
<div class="bg-nc-charcoal/[0.08] border border-nc-charcoal/[0.15] rounded-lg px-6 py-5">
  <div class="font-extrabold text-[18px] text-nc-charcoal mb-1">{{ b.titulo }}</div>
  <div class="text-nc-orange-text-onbrand text-[15px]">{{ b.desc }}</div>
</div>
```

- [ ] **Step 5: Write `templates/organisms/financing_section.html`**

```html
<section id="financiacion" class="bg-nc-orange px-12 py-20">
  <div class="max-w-[1280px] mx-auto grid grid-cols-1 nc:grid-cols-2 gap-12 items-center">
    <div>
      {% include "molecules/section_heading.html" with variant="financiacion" eyebrow="Financiación" title="Estrena tu motocarro sin pagarlo todo de contado" %}
      <p class="text-nc-orange-text-onbrand text-[17px] leading-[1.6] mb-7">Te asesoramos para encontrar el plan de crédito que se ajuste a tu negocio, con trámite rápido y respaldo directo de Norcargueros.</p>
      {% include "atoms/button.html" with href="https://wa.me/573133053895?text=Hola%2C%20quiero%20informaci%C3%B3n%20sobre%20financiaci%C3%B3n" label="Solicitar información" variant="dark" %}
    </div>
    <div class="flex flex-col gap-4">
      {% for b in beneficios %}
      {% include "molecules/benefit_card.html" with b=b %}
      {% endfor %}
    </div>
  </div>
</section>
```

- [ ] **Step 6: Write `templates/organisms/about_section.html`**

```html
<section id="nosotros" class="px-12 py-24 max-w-[1280px] mx-auto grid grid-cols-1 nc:grid-cols-2 gap-14 items-center">
  {% include "atoms/image_placeholder.html" with height_class="h-[400px]" label="foto del equipo o local" %}
  <div>
    {% include "molecules/section_heading.html" with variant="nosotros" eyebrow="Sobre nosotros" title="Trabajamos donde tú trabajas" %}
    <p class="text-nc-text-soft text-[17px] leading-[1.7] mb-4">Norcargueros nació en Cúcuta para llevar motocarros de trabajo confiables y repuestos originales a comerciantes, transportadores y emprendedores de la región.</p>
    <p class="text-nc-text-soft text-[17px] leading-[1.7]">No solo vendemos: acompañamos a nuestros clientes con soporte técnico, disponibilidad de repuestos y planes de financiación pensados para el día a día del trabajo.</p>
  </div>
</section>
```

- [ ] **Step 7: Write `templates/organisms/contact_section.html`**

```html
<section id="contacto" class="bg-nc-charcoal px-12 py-24">
  <div class="max-w-[1280px] mx-auto grid grid-cols-1 nc:grid-cols-2 gap-14">
    <div>
      {% include "molecules/section_heading.html" with variant="contacto" eyebrow="Contacto" title="Hablemos de tu próximo motocarro" %}
      <div class="flex flex-col gap-5 mb-8">
        <div class="flex gap-3.5 items-center">
          {% include "atoms/icon_dot.html" %}
          <span class="text-nc-ondark text-[17px]">Cúcuta, Norte de Santander</span>
        </div>
        <div class="flex gap-3.5 items-center">
          {% include "atoms/icon_dot.html" %}
          <span class="text-nc-ondark text-[17px]">313 305 3895</span>
        </div>
      </div>
      {% include "atoms/button.html" with href="https://wa.me/573133053895?text=Hola%2C%20quiero%20m%C3%A1s%20informaci%C3%B3n" label="Escribir por WhatsApp" variant="primary" %}
    </div>
    {% include "atoms/image_placeholder.html" with height_class="h-[320px]" label="mapa de ubicación en Cúcuta" %}
  </div>
</section>
```

- [ ] **Step 8: Include all three in `templates/pages/landing.html`** (final ordering)

```html
{% extends "templates/base.html" %}
{% block title %}Norcargueros | Motocarros y Repuestos en Cúcuta, Norte de Santander{% endblock %}
{% block content %}
<div class="w-full overflow-x-clip">
  {% include "organisms/header_nav.html" %}
  {% include "organisms/hero.html" %}
  {% include "organisms/models_grid.html" %}
  {% include "organisms/specs_section.html" %}
  {% include "organisms/parts_section.html" %}
  {% include "organisms/financing_section.html" %}
  {% include "organisms/about_section.html" %}
  {% include "organisms/contact_section.html" %}
  {% include "organisms/footer.html" %}
</div>
{% endblock %}
```

- [ ] **Step 9: Build CSS and run tests**

```bash
pnpm run build
.venv/Scripts/python.exe manage.py test catalog
```

Expected: `OK` (all tests so far).

- [ ] **Step 10: Commit**

```bash
git add templates catalog/views.py catalog/tests.py
git commit -m "Add financiacion, nosotros and contacto sections"
```

---

### Task 11: SEO (title, meta, Open Graph, JSON-LD, heading hierarchy)

**Files:**
- Modify: `templates/pages/landing.html` (fill `{% block meta %}` and `{% block structured_data %}`)
- Modify: `catalog/tests.py` (append `SeoTest`)

**Interfaces:**
- Consumes: `{% block meta %}`/`{% block structured_data %}` defined in `templates/templates/base.html` (Task 6).
- Produces: nothing consumed by later tasks — this is the last content task before manual verification.

- [ ] **Step 1: Append the failing tests to `catalog/tests.py`**

```python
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
```

- [ ] **Step 2: Run tests to confirm they fail**

Run: `.venv/Scripts/python.exe manage.py test catalog.tests.SeoTest`
Expected: `AssertionError` — `{% block meta %}` is empty.

- [ ] **Step 3: Fill in the meta/structured-data blocks in `templates/pages/landing.html`**

Add right after `{% block title %}...{% endblock %}`:

```html
{% block meta %}
<meta name="description" content="Venta de motocarros de carga y repuestos originales en Cúcuta, Norte de Santander. Financiación, soporte técnico y respaldo directo de Norcargueros.">
<meta name="keywords" content="motocarros Cúcuta, motocargueros Norte de Santander, repuestos motocarro, venta motocarros Colombia, motocarro de carga Cúcuta">
<link rel="canonical" href="https://norcargueros.com/">
<meta property="og:type" content="business.business">
<meta property="og:title" content="Norcargueros | Motocarros y Repuestos en Cúcuta">
<meta property="og:description" content="Motocarros de trabajo resistentes y repuestos originales en Cúcuta. Financiación y respaldo técnico incluidos.">
<meta property="og:locale" content="es_CO">
<meta name="twitter:card" content="summary_large_image">
{% endblock %}
{% block structured_data %}
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "AutoDealer",
  "name": "Norcargueros",
  "description": "Venta de motocarros de carga y repuestos originales en Cúcuta, Norte de Santander.",
  "areaServed": ["Cúcuta", "Norte de Santander", "Colombia"],
  "address": {
    "@type": "PostalAddress",
    "addressLocality": "Cúcuta",
    "addressRegion": "Norte de Santander",
    "addressCountry": "CO"
  },
  "telephone": "+573133053895",
  "priceRange": "$$"
}
</script>
{% endblock %}
```

- [ ] **Step 4: Run tests to confirm they pass**

Run: `.venv/Scripts/python.exe manage.py test catalog.tests.SeoTest`
Expected: `OK` (3 tests).

- [ ] **Step 5: Commit**

```bash
git add templates/pages/landing.html catalog/tests.py
git commit -m "Complete SEO meta, Open Graph and JSON-LD for landing page"
```

---

### Task 12: Manual verification in the browser

**Files:** none (verification only).

**Interfaces:** none — this task consumes the fully assembled page from Tasks 1–11 and produces no code.

- [ ] **Step 1: Run the full automated test suite**

Run: `.venv/Scripts/python.exe manage.py test`
Expected: `OK`, all tests from Tasks 3–11 passing together.

- [ ] **Step 2: Create a superuser for admin checks**

```bash
.venv/Scripts/python.exe manage.py createsuperuser
```

Follow the prompts (any local username/password) — this is for local verification only, not a real credential.

- [ ] **Step 3: Start the Tailwind watcher and the Django dev server**

In one terminal:

```bash
pnpm run dev
```

In a second terminal:

```bash
.venv/Scripts/python.exe manage.py runserver
```

- [ ] **Step 4: Verify in the browser at `http://127.0.0.1:8000/`**

Desktop width (>860px):
- Header nav shows all 5 links + orange WhatsApp button; hamburger is hidden.
- Hero shows the 64px headline, both CTAs, and the placeholder image block.
- Catálogo grid shows 3 columns (MTC 200/250/300) with tags and "Ver ficha técnica →" links.
- Fichas técnicas shows 3 columns with all 5 specs per model, orange top border.
- Repuestos shows 4 columns. Click each filter pill ("Todos", "Motor", "Frenos y suspensión", "Eléctricos", "Carrocería y cabinas") and confirm the grid updates via htmx (network tab shows a `GET /repuestos/filtro/...` request, no full page reload) and the clicked pill turns dark/active.
- Financiación section has the orange background, left copy + CTA, right 3 benefit cards.
- Sobre nosotros and Contacto sections match the prototype's copy, image placeholder, and WhatsApp CTA; confirm **no contact form** is present.
- Footer shows the compact logo + copyright.

Resize the browser below 860px width and verify:
- Nav links and desktop WhatsApp button disappear; hamburger icon appears.
- Click the hamburger: the mobile menu panel opens with all 5 links + WhatsApp link.
- Click a link in the mobile menu: page scrolls to the target section **and** the menu closes.
- Catálogo/Fichas técnicas grids collapse to 1 column; Repuestos grid collapses to 2 columns; Financiación/Nosotros/Contacto grids collapse to 1 column.

- [ ] **Step 5: Verify admin content editing**

Go to `http://127.0.0.1:8000/admin/`, log in with the superuser, open **Motocarros** and confirm the 3 seeded rows are editable with inline specs; open **Repuestos** and confirm the category filter/list works.

- [ ] **Step 6: View page source and confirm SEO tags**

Confirm `<title>`, `<meta name="description">`, `<link rel="canonical">`, Open Graph tags, and the JSON-LD `<script type="application/ld+json">` block are present exactly as specified, and that there is exactly one `<h1>` on the page.

- [ ] **Step 7: Report results to the user**

Summarize pass/fail for each check above. If everything passes, the landing page implementation is complete.
