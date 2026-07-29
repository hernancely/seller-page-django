from django.core.management.base import BaseCommand

from catalog.startup import ensure_default_admin


class Command(BaseCommand):
    help = "Ensure the default Administrador superuser exists."

    def handle(self, *args, **options):
        ensure_default_admin()
        self.stdout.write(self.style.SUCCESS("Administrador superuser ensured."))
