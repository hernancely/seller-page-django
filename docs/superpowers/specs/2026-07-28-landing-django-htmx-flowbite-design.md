# Landing Norcargueros — Django + htmx + Flowbite (Atomic Design)

## Contexto y objetivo

Recrear en Django el prototipo visual `Norcargueros.dc.html` (landing de venta de motocarros
de carga y repuestos en Cúcuta, Norte de Santander) siguiendo el patrón Atomic Design, usando
htmx para la interactividad y Flowbite como librería de clases utilitarias sobre Tailwind CSS.

El prototipo (`Norcargueros.dc.html`) y el handoff (`README.md`) son alta fidelidad: colores,
tipografía, espaciados y copys son finales. Este spec resuelve las decisiones de arquitectura e
infraestructura que el handoff no cubría, y dos discrepancias encontradas entre el handoff y el
propio prototipo.

## Decisiones de alcance (resueltas con el usuario)

1. **Filtro de repuestos por categoría**: el prototipo visual no muestra botones de filtro, pero
   el handoff pide soporte htmx para filtrar. Se agrega una fila de pills de categoría
   ("Todos" + Motor / Frenos y suspensión / Eléctricos / Carrocería y cabinas) sobre el grid de
   repuestos. Click hace `hx-get` a una vista de filtro y reemplaza `#parts-grid`.
2. **Formulario de contacto**: el handoff menciona "formulario de contacto (post + swap de
   confirmación)" con htmx, pero la sección Contacto del prototipo no tiene ningún `<form>`,
   solo datos de contacto + CTA de WhatsApp + mapa. **Se descarta el formulario.** La sección
   Contacto se recrea tal cual el prototipo: sin campos, sin backend de contacto.
3. **Imágenes**: todas las fotos son placeholders pendientes de material real del cliente. Se
   usan imágenes de stock temporales de Lorem Picsum, sembradas por slug del objeto
   (`https://picsum.photos/seed/<slug>/<w>/<h>`) para que sean estables entre recargas. Los
   modelos tienen `ImageField` nullable/blank para que cuando lleguen fotos reales se suban desde
   el admin sin tocar templates ni código.
4. **Beneficios de financiación**: el handoff no los incluye en el data model sugerido (solo
   Motocarro/Spec/CategoriaRepuesto/Repuesto). Se mantienen como datos estáticos en la vista, no
   se modelan en base de datos.
5. **Build de CSS/JS**: Tailwind CSS v4 con pipeline de producción real vía **pnpm** (no CDN).
   Config CSS-first (`@theme` en vez de `tailwind.config.js`), con los tokens `oklch(...)` del
   handoff puestos directo en el theme. Flowbite se usa como `@plugin` de Tailwind solo por sus
   clases utilitarias (grid, cards, navbar) — no dependemos de su JS de componentes; htmx es la
   única fuente de interactividad dinámica. htmx se vendoriza como archivo estático servido por
   Django (no CDN en runtime), instalado como dependencia de pnpm y copiado a `static/js/`.

## Stack verificado en el entorno

- Python 3.14.6, pip 26.1.2
- Node v26.5.0, pnpm 11.10.0, npm 11.17.0
- git 2.55.0
- Django (última estable vía pip), SQLite para desarrollo

## Arquitectura

```
norcargueros/
├── manage.py
├── package.json, pnpm-lock.yaml          # tailwindcss v4, @tailwindcss/cli, flowbite, htmx.org
├── .gitignore                            # venv, node_modules, __pycache__, db.sqlite3, static/css/style.css
├── requirements.txt                      # django
├── static/
│   ├── src/input.css                     # @import "tailwindcss"; @theme {...}; @plugin "flowbite/plugin"; @source "../../templates"
│   ├── css/style.css                     # output del build (generado, no se commitea)
│   └── js/htmx.min.js                    # vendorizado desde node_modules/htmx.org/dist
├── templates/
│   ├── atoms/
│   │   ├── button.html                   # variantes: primary (naranja), outline
│   │   ├── badge.html                    # pill naranja claro, usado en tags de modelo
│   │   ├── input.html                    # (reservado, sin uso actual — no hay formularios)
│   │   ├── logo.html                     # barra acento + wordmark NORCARGUEROS
│   │   └── icon_dot.html                 # punto naranja usado en bullets de contacto
│   ├── molecules/
│   │   ├── model_card.html               # catálogo destacado
│   │   ├── spec_card.html                # ficha técnica completa de un modelo (incluye spec_row inline)
│   │   ├── part_card.html
│   │   ├── nav_link.html
│   │   └── benefit_card.html
│   ├── organisms/
│   │   ├── header_nav.html               # sticky, menú móvil con estado htmx (ver Interacciones)
│   │   ├── hero.html
│   │   ├── models_grid.html
│   │   ├── specs_section.html
│   │   ├── parts_grid.html               # incluye pills de filtro + grid (target de htmx)
│   │   ├── financing_section.html
│   │   ├── about_section.html
│   │   ├── contact_section.html
│   │   └── footer.html
│   ├── templates/base.html               # <head> SEO/meta/JSON-LD, carga static/css/style.css + htmx.min.js
│   └── pages/landing.html                # extiende base.html, incluye los organisms con datos reales
├── norcargueros/                         # paquete de settings del proyecto
│   ├── settings.py, urls.py, wsgi.py, asgi.py
└── catalog/
    ├── models.py                         # Motocarro, Spec, CategoriaRepuesto, Repuesto
    ├── admin.py                          # ModelAdmin para los 4 modelos (edición de contenido sin código)
    ├── views.py                          # LandingView (TemplateView), PartsFilterView
    ├── urls.py
    ├── migrations/                       # incluye data migration con el contenido inicial del prototipo
    └── tests/
        └── test_views.py                 # LandingView 200 + contexto correcto; PartsFilterView filtra bien
```

## Modelo de datos

```python
class Motocarro(models.Model):
    nombre = models.CharField(max_length=50)          # "MTC 200"
    slug = models.SlugField(unique=True)               # "mtc-200" (para seed de imagen y URLs futuras)
    descripcion = models.TextField()
    tags = models.JSONField(default=list)               # ["Carga liviana", "Urbano"]
    imagen = models.ImageField(upload_to="motocarros/", null=True, blank=True)
    orden = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["orden"]

    @property
    def imagen_url(self):
        if self.imagen:
            return self.imagen.url
        return f"https://picsum.photos/seed/{self.slug}/640/440"


class Spec(models.Model):
    motocarro = models.ForeignKey(Motocarro, related_name="specs", on_delete=models.CASCADE)
    label = models.CharField(max_length=40)             # "Motor"
    value = models.CharField(max_length=40)             # "200cc"
    orden = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["orden"]


class CategoriaRepuesto(models.Model):
    nombre = models.CharField(max_length=50)
    slug = models.SlugField(unique=True)

    def __str__(self):
        return self.nombre


class Repuesto(models.Model):
    nombre = models.CharField(max_length=60)
    slug = models.SlugField(unique=True)
    descripcion = models.CharField(max_length=120)
    categoria = models.ForeignKey(CategoriaRepuesto, on_delete=models.SET_NULL, null=True, related_name="repuestos")
    imagen = models.ImageField(upload_to="repuestos/", null=True, blank=True)
    orden = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["orden"]

    @property
    def imagen_url(self):
        if self.imagen:
            return self.imagen.url
        return f"https://picsum.photos/seed/{self.slug}/400/320"
```

Contenido inicial (data migration), tomado del prototipo:
- Motocarros: MTC 200 (600kg, 200cc, 65km/h, 5 vel, 12L, tags Carga liviana/Urbano), MTC 250
  (800kg, 250cc, 70km/h, 5 vel, 13L, tags Comercio/Reparto), MTC 300 (1000kg, 300cc, 75km/h,
  5 vel, 15L, tags Trabajo pesado/Rural).
- Categorías + repuestos: Motor ("Pistones, cilindros, empaques y más"), Frenos y suspensión
  ("Pastillas, discos, amortiguadores"), Eléctricos ("Baterías, luces, arranque"), Carrocería y
  cabinas ("Latonería, vidrios, estructura").

## Vistas y URLs

- `GET /` → `LandingView` (TemplateView): contexto con `motocarros` (con `specs` prefetched),
  `categorias`, `repuestos` (todos, sin filtrar), `beneficios` (lista estática de 3 dicts en la
  vista, igual que el prototipo: Trámite rápido / Cuotas flexibles / Respaldo directo).
- `GET /repuestos/filtro/?categoria=<slug|"todos">` → `PartsFilterView`: filtra `Repuesto` por
  categoría (o todos si `"todos"`/ausente) y renderiza **solo** `organisms/parts_grid.html`
  (sin `base.html`), como partial htmx. Response usado con `hx-get` + `hx-target="#parts-grid"`
  + `hx-swap="outerHTML"` desde cada pill de categoría.

## Interacciones

- **Menú móvil**: el prototipo usa estado de componente (`menuOpen`) porque es un framework
  reactivo (DC). En Django no hay estado de servidor por request para esto — se recrea con CSS
  puro: checkbox oculto + `<label>` hamburguesa (patrón "checkbox hack") o `<details>/<summary>`,
  sin JS custom, para respetar "evitar JS custom fuera de htmx" del handoff. Mismo breakpoint
  860px, mismo comportamiento visual (panel vertical full-width con los links).
- **Filtro de repuestos**: pills de categoría con `hx-get`, `hx-target="#parts-grid"`,
  `hx-swap="outerHTML"`, `hx-push-url="false"`. La pill activa se marca con estilo distinto
  (recibida como contexto `categoria_activa` en el partial).
- **Anclas**: `#motocarros`, `#repuestos`, `#financiacion`, `#nosotros`, `#contacto` — scroll
  nativo del navegador, sin JS.
- **CTAs de WhatsApp**: enlaces `https://wa.me/573133053895?text=...` idénticos al prototipo,
  un mensaje distinto por sección.

## SEO

Igual al prototipo, en `templates/templates/base.html` con bloques Django (`{% block title %}`,
`{% block meta_description %}`, etc.) para que `pages/landing.html` los rellene:
- `<title>`: "Norcargueros | Motocarros y Repuestos en Cúcuta, Norte de Santander"
- `meta description` y `meta keywords` con términos locales
- `<link rel="canonical">` a `https://norcargueros.com/`
- Open Graph (`og:type=business.business`, `og:title`, `og:description`, `og:locale=es_CO`) +
  Twitter card `summary_large_image`
- JSON-LD `schema.org/AutoDealer` con `address` (Cúcuta, Norte de Santander, CO),
  `telephone=+573133053895`, `areaServed`, `priceRange`
- Un solo `<h1>` en el hero, `<h2>` por sección
- `alt` descriptivo en cada `<img>` (ej. "Motocarro MTC 250 cargando mercancía en Cúcuta")

## Testing

- `catalog/tests/test_views.py`:
  - `LandingView` responde 200, incluye los 3 motocarros con sus specs, las 4 categorías y
    beneficios en el contexto, y renderiza el `<h1>` esperado.
  - `PartsFilterView` sin parámetro devuelve los 4 repuestos; con `?categoria=motor` devuelve
    solo los de esa categoría; con slug inexistente devuelve grid vacío (sin error 500).
- Se sigue TDD: tests antes de la implementación de vistas/modelos donde aplique.

## Fuera de alcance

- Formulario de contacto (ver decisión #2).
- Modelo de datos para beneficios de financiación (quedan estáticos).
- Componentes JS de Flowbite (modales, dropdowns) — no se usan.
- Subida real de fotos del cliente — se deja el mecanismo (`ImageField` + admin) listo, pero no
  hay fotos reales que cargar en este trabajo.
- Despliegue/hosting — fuera del alcance de este spec (solo desarrollo local).
