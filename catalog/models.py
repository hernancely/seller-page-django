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
