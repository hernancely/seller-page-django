# Handoff: Landing Norcargueros (Motocarros y Repuestos)

## Overview
Landing page para Norcargueros, empresa de venta de motocarros de carga y repuestos en Cúcuta, Norte de Santander. Objetivo: mostrar catálogo de modelos, fichas técnicas, repuestos, financiación, y captar contacto por WhatsApp. Incluye SEO local (title, meta description, Schema.org `AutoDealer`, JSON-LD) orientado a posicionar en búsquedas de la zona.

## Sobre los archivos de diseño
`Norcargueros.dc.html` es un **prototipo de referencia visual** hecho en HTML/CSS inline (no producción). La tarea es **recrear este diseño en Django + htmx + Flowbite**, siguiendo el patrón **Atomic Design**, no copiar el HTML tal cual.

## Fidelidad
**Alta fidelidad (hifi)**: colores, tipografía, espaciados y textos son finales (placeholders de copy reales, listos para reemplazar imágenes). Recrear pixel-a-pixel usando Tailwind/Flowbite utility classes equivalentes a los valores dados abajo.

## Arquitectura objetivo: Atomic Design + Django + htmx + Flowbite

```
templates/
  atoms/       -> button.html, badge.html, input.html, logo.html, icon_dot.html
  molecules/   -> model_card.html, part_card.html, spec_row.html, nav_link.html, benefit_card.html
  organisms/   -> header_nav.html, hero.html, models_grid.html, specs_section.html,
                  parts_grid.html, financing_section.html, about_section.html,
                  contact_section.html, footer.html
  templates/   -> base.html   (head + SEO meta + Flowbite/htmx script tags + skeleton)
  pages/       -> landing.html (extiende base.html, incluye los organisms con datos reales)

apps/
  catalog/
    models.py    -> Motocarro, Spec (FK a Motocarro), Repuesto, Categoria
    views.py     -> LandingView (TemplateView), PartsFilterView (htmx partial)
    urls.py
```

**htmx**: usar para filtro de repuestos por categoría (`hx-get` a `PartsFilterView`, `hx-target="#parts-grid"`, respuesta = solo `organisms/parts_grid.html` renderizado sin `base.html`), y para el formulario de contacto (post + swap de confirmación). Evitar JS custom fuera de esto.

**Flowbite**: solo como librería de clases utilitarias (grid, cards, navbar). Si hay conflicto entre su JS de componentes (modales, dropdowns) y htmx, usar htmx como fuente de verdad de interactividad.

## Screens / Secciones (todas en una sola página, scroll con anclas)

### 1. Header (`organisms/header_nav.html`)
- Sticky, `top:0`, `z-index:50`, fondo `oklch(0.16 0.01 40)` (carbón oscuro), padding `16px 32px`, shadow `0 2px 12px rgba(0,0,0,.25)`.
- Izquierda: barra vertical acento `14x28px` color `oklch(0.68 0.19 45)` (naranja) + wordmark "NORCARGUEROS", Barlow Condensed 800, 26px, blanco.
- Nav (oculto <860px): links Motocarros / Repuestos / Financiación / Nosotros / Contacto — Barlow 600, 16px, color `#e8e6e2`.
- Derecha: botón WhatsApp (oculto <860px, reemplazado por hamburguesa) — fondo naranja, texto oscuro, 700, 15px, radius 4px. En móvil: botón hamburguesa (3 barras blancas) que abre menú vertical full-width con los mismos links + WhatsApp.
- Breakpoint: 860px.

### 2. Hero (`organisms/hero.html`)
- Grid 2 columnas (1.1fr/1fr) >860px, 1 columna en móvil. Fondo carbón oscuro, padding `80px 48px`, min-height 560px.
- Eyebrow naranja uppercase "Motocarros y repuestos", 18px 700.
- H1 "FUERZA PARA TU NEGOCIO" — Barlow Condensed 800, 64px, blanco, line-height 1.02.
- Párrafo gris claro `#c8c5c0`, 19px, max-width 520px.
- 2 CTAs: "Ver motocarros" (fondo naranja) y "Cotizar por WhatsApp" (outline).
- Imagen: slot de foto de motocarro en uso (420px alto, rounded 8px).

### 3. Catálogo destacado (`organisms/models_grid.html` + `molecules/model_card.html`)
- Grid de 3 columnas (1 en móvil), max-width 1280px, padding 96px 48px.
- Card: imagen 220px, nombre (Barlow Condensed 800, 28px), descripción, tags (badges naranja claro pill), link "Ver ficha técnica →".
- 3 modelos: **MTC 200** (carga liviana/urbano), **MTC 250** (comercio/reparto), **MTC 300** (trabajo pesado/rural).

### 4. Fichas técnicas (`organisms/specs_section.html` + `molecules/spec_row.html`)
- Fondo gris claro `oklch(0.96 0.008 70)`. Grid 3 columnas, cards blancas con borde superior naranja 4px.
- Cada card: nombre modelo + tabla de specs (label izq gris / value der bold): Motor, Carga máxima, Velocidad máx., Caja de cambios, Tanque.
- Ver valores exactos en el modelo de datos (sección Assets/Data abajo).

### 5. Repuestos (`organisms/parts_grid.html` + `molecules/part_card.html`)
- Grid 4 columnas (2 en móvil <860px). Card: imagen 160px + nombre + descripción corta.
- 4 categorías: Motor, Frenos y suspensión, Eléctricos, Carrocería y cabinas.
- CTA final centrado: "Consultar disponibilidad de repuesto" (WhatsApp).
- **htmx target**: este grid debe soportar filtro por categoría vía `hx-get`.

### 6. Financiación (`organisms/financing_section.html`)
- Fondo naranja de marca `oklch(0.68 0.19 45)`. Grid 2 columnas.
- Izquierda: título + copy + CTA "Solicitar información" (fondo oscuro).
- Derecha: 3 tarjetas de beneficio (fondo oscuro translúcido 8%): Trámite rápido, Cuotas flexibles, Respaldo directo.

### 7. Sobre nosotros (`organisms/about_section.html`)
- Grid 2 columnas: imagen (slot equipo/local, 400px) + texto (2 párrafos + título).

### 8. Contacto (`organisms/contact_section.html`)
- Fondo carbón oscuro. Grid 2 columnas: datos de contacto (ciudad + teléfono, bullets con punto naranja) + CTA WhatsApp | imagen de mapa (slot).
- Datos: Cúcuta, Norte de Santander · 313 305 3895.

### 9. Footer
- Fondo carbón más oscuro `oklch(0.12 0.008 40)`, logo mini + copyright.

## Interacciones & Comportamiento
- Menú móvil: toggle abre/cierra panel vertical (estado `menuOpen`), cierra al hacer click en un link.
- Todos los CTAs de WhatsApp usan `https://wa.me/573133053895?text=...` con mensaje pre-cargado distinto por sección.
- Links de ancla (`#motocarros`, `#repuestos`, etc.) hacen scroll a cada `<section id="...">`.
- Responsive breakpoint único: 860px (nav → hamburguesa, grids de 3→1, grid de 4→2).

## SEO (ya resuelto en el prototipo, debe mantenerse)
- `<title>`: "Norcargueros | Motocarros y Repuestos en Cúcuta, Norte de Santander"
- `<meta name="description">` y `<meta name="keywords">` con términos locales (motocarros Cúcuta, Norte de Santander, etc.)
- `<link rel="canonical">`
- Open Graph (`og:title`, `og:description`, `og:locale es_CO`) + Twitter card
- JSON-LD `schema.org/AutoDealer` con `address` (Cúcuta, Norte de Santander, CO), `telephone`, `areaServed`
- Recomendado en Django: usar `django-meta` o bloques de template para inyectar estos meta por página, y Google Business Profile + backlinks locales para reforzar posicionamiento (fuera del alcance del HTML).
- Mantener heading hierarchy (un solo `<h1>` en hero, `<h2>` por sección).
- Servir imágenes reales con `alt` descriptivo (ej. "Motocarro MTC 250 cargando mercancía en Cúcuta") — el prototipo usa placeholders `<image-slot>`.

## Design Tokens

**Colores**
- Naranja marca (acento/CTA): `oklch(0.68 0.19 45)` — `#E08A3E`
- Naranja oscuro (hover/texto sobre naranja): `oklch(0.58 0.19 45)` / `oklch(0.4 0.15 45)`
- Carbón oscuro (header/hero/footer/contacto): `oklch(0.16 0.01 40)` — `#2B2620`
- Carbón más oscuro (footer): `oklch(0.12 0.008 40)`
- Fondo general: `oklch(0.98 0.006 70)` (casi blanco cálido)
- Fondo sección gris: `oklch(0.96 0.008 70)`
- Texto principal: `oklch(0.19 0.01 50)`
- Texto secundario: `oklch(0.4 0.01 50)` / `oklch(0.5 0.01 50)`
- Texto sobre oscuro: `#e8e6e2`, `#c8c5c0`

**Tipografía**
- Display/headings: `Barlow Condensed`, weight 700–800
- Body/UI: `Barlow`, weight 400–700
- Google Fonts: `Barlow+Condensed:wght@600;700;800` + `Barlow:wght@400;500;600;700`

**Espaciado / radios**
- Secciones: padding `96px 48px` (80px en hero)
- Radius estándar cards/botones: `4px`–`8px`
- Badges/pills: `20px` radius
- Gap grids: `24px`–`32px`

## Data model sugerido (Django)

```python
class Motocarro(models.Model):
    nombre = models.CharField(max_length=50)  # "MTC 200"
    descripcion = models.TextField()
    tags = models.JSONField(default=list)  # ["Carga liviana", "Urbano"]
    imagen = models.ImageField(upload_to="motocarros/")
    orden = models.PositiveIntegerField(default=0)

class Spec(models.Model):
    motocarro = models.ForeignKey(Motocarro, related_name="specs", on_delete=models.CASCADE)
    label = models.CharField(max_length=40)   # "Motor"
    value = models.CharField(max_length=40)   # "200cc"
    orden = models.PositiveIntegerField(default=0)

class CategoriaRepuesto(models.Model):
    nombre = models.CharField(max_length=50)

class Repuesto(models.Model):
    nombre = models.CharField(max_length=60)
    descripcion = models.CharField(max_length=120)
    categoria = models.ForeignKey(CategoriaRepuesto, on_delete=models.SET_NULL, null=True)
    imagen = models.ImageField(upload_to="repuestos/")
```

Contenido inicial a migrar (del prototipo):
- Modelos: MTC 200 (600kg, 200cc, 65km/h, 5 vel, 12L), MTC 250 (800kg, 250cc, 70km/h, 5 vel, 13L), MTC 300 (1000kg, 300cc, 75km/h, 5 vel, 15L)
- Categorías repuestos: Motor, Frenos y suspensión, Eléctricos, Carrocería y cabinas
- Beneficios financiación: Trámite rápido, Cuotas flexibles, Respaldo directo

## Assets
Todas las imágenes son **placeholders** (`<image-slot>`) pendientes de fotos reales del cliente: hero (motocarro en uso), 3 fotos de modelos, 4 fotos de repuestos, foto de equipo/local, mapa de ubicación. Ningún ícono de librería externa se usa — reemplazar por fotografía real antes de publicar.

## Files
- `Norcargueros.dc.html` — prototipo HTML de referencia completo (incluido en este handoff)
