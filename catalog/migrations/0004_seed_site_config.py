from django.db import migrations


def seed_site_config(apps, schema_editor):
    SiteConfig = apps.get_model("catalog", "SiteConfig")
    SiteConfig.objects.create()


def remove_site_config(apps, schema_editor):
    apps.get_model("catalog", "SiteConfig").objects.all().delete()


class Migration(migrations.Migration):
    dependencies = [("catalog", "0003_siteconfig")]
    operations = [migrations.RunPython(seed_site_config, remove_site_config)]
