from datetime import time
from decimal import Decimal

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
        return None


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
        return None


class SiteConfig(models.Model):
    whatsapp_numero = models.CharField(
        max_length=20,
        default="573133053895",
        help_text="Número de WhatsApp con indicativo de país, solo dígitos (ej. 573133053895).",
    )
    gtm_id = models.CharField(
        max_length=20,
        blank=True,
        default="GTM-KHN9NB6H",
        help_text="ID del contenedor de Google Tag Manager (ej. GTM-XXXXXXX). Déjalo vacío para desactivarlo.",
    )
    hero_imagen = models.ImageField(upload_to="site/", null=True, blank=True)
    nosotros_imagen = models.ImageField(upload_to="site/", null=True, blank=True)

    direccion = models.CharField(
        max_length=200,
        blank=True,
        default="Calle 7, Barrio Latino, Cúcuta",
        help_text="Dirección visible en el sitio y en los datos estructurados (schema.org).",
    )
    mapa_lat = models.DecimalField(
        max_digits=9,
        decimal_places=7,
        default=Decimal("7.8907846"),
        help_text="Latitud del punto en Google Maps.",
    )
    mapa_lng = models.DecimalField(
        max_digits=10,
        decimal_places=7,
        default=Decimal("-72.4999071"),
        help_text="Longitud del punto en Google Maps.",
    )
    horario_semana_apertura = models.TimeField(
        default=time(8, 0), help_text="Hora de apertura, lunes a viernes."
    )
    horario_semana_cierre = models.TimeField(
        default=time(18, 0), help_text="Hora de cierre, lunes a viernes."
    )
    horario_sabado_apertura = models.TimeField(
        default=time(8, 0), help_text="Hora de apertura los sábados."
    )
    horario_sabado_cierre = models.TimeField(
        default=time(14, 0), help_text="Hora de cierre los sábados."
    )

    class Meta:
        verbose_name = "Configuración del sitio"
        verbose_name_plural = "Configuración del sitio"

    def __str__(self):
        return "Configuración del sitio"

    @property
    def hero_imagen_url(self):
        if self.hero_imagen:
            return self.hero_imagen.url
        return None

    @property
    def nosotros_imagen_url(self):
        if self.nosotros_imagen:
            return self.nosotros_imagen.url
        return None

    @property
    def mapa_embed_url(self):
        return f"https://maps.google.com/maps?q={self.mapa_lat},{self.mapa_lng}&z=16&output=embed"

    @property
    def mapa_link_url(self):
        return f"https://www.google.com/maps?q={self.mapa_lat},{self.mapa_lng}"
