from django.contrib import admin

from .models import CategoriaRepuesto, Motocarro, Repuesto, SiteConfig, Spec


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


@admin.register(SiteConfig)
class SiteConfigAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return not SiteConfig.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False
