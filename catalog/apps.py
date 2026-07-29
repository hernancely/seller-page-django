import sys

from django.apps import AppConfig


class CatalogConfig(AppConfig):
    name = 'catalog'

    def ready(self):
        if "runserver" in sys.argv:
            from catalog.startup import ensure_default_admin

            ensure_default_admin()
