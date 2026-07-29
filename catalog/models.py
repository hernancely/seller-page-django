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
    mapa_imagen = models.ImageField(upload_to="site/", null=True, blank=True)

    class Meta:
        verbose_name = "Configuración del sitio"
        verbose_name_plural = "Configuración del sitio"

    def __str__(self):
        return "Configuración del sitio"

    @property
    def hero_imagen_url(self):
        if self.hero_imagen:
            return self.hero_imagen.url
        return "https://picsum.photos/seed/norcargueros-hero/1200/840"

    @property
    def nosotros_imagen_url(self):
        if self.nosotros_imagen:
            return self.nosotros_imagen.url
        return "https://picsum.photos/seed/norcargueros-nosotros/900/800"

    @property
    def mapa_imagen_url(self):
        if self.mapa_imagen:
            return self.mapa_imagen.url
        return "https://picsum.photos/seed/norcargueros-mapa/900/640"
