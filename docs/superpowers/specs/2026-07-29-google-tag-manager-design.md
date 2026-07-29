# Google Tag Manager — Design

## Objetivo
Instalar el contenedor de Google Tag Manager (`GTM-KHN9NB6H`) en todas las páginas del sitio, siguiendo el patrón existente de configuración editable desde el admin de Django (`SiteConfig`, ya usado para `whatsapp_numero`).

## Cambios

1. **Modelo** (`catalog/models.py`, clase `SiteConfig`): nuevo campo
   ```python
   gtm_id = models.CharField(
       max_length=20,
       blank=True,
       default="GTM-KHN9NB6H",
       help_text="ID del contenedor de Google Tag Manager. Déjalo vacío para desactivarlo.",
   )
   ```
2. **Migración**: `AddField` simple (mismo patrón que `0005_siteconfig_whatsapp_numero.py`). Django aplica el default a la fila existente; no requiere data migration aparte.
3. **Template** (`templates/templates/base.html`):
   - Script de GTM dentro de `{% if site_config.gtm_id %}...{% endif %}`, lo más arriba posible en `<head>`.
   - `<noscript>` de GTM dentro del mismo `if`, inmediatamente después de la apertura de `<body>`.
   - Envolver en el `if` permite desactivar GTM vaciando el campo desde el admin, sin tocar código.
4. **Admin** (`catalog/admin.py`): sin cambios — `SiteConfigAdmin` no restringe `fields`, el campo nuevo aparece automáticamente.
5. **Tests** (`catalog/tests.py`): un test que verifique que `GTM-KHN9NB6H` aparece en la respuesta de `landing`, siguiendo el patrón de `test_whatsapp_number_is_editable_from_site_config`.

## Fuera de alcance
- No se crea un context processor global: hoy solo existe una página (`landing.html`) y ya es la única vista que inyecta `site_config` al contexto, igual que para `whatsapp_numero`.

## Aprobación
Diseño aprobado por el usuario en conversación (2026-07-29).
