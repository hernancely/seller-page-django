from django.db import migrations

MOTOCARROS = [
    {
        "nombre": "MTC 200",
        "slug": "mtc-200",
        "descripcion": "Ideal para carga liviana y trayectos urbanos, bajo consumo de combustible.",
        "tags": ["Carga liviana", "Urbano"],
        "orden": 0,
        "specs": [
            ("Motor", "200cc"),
            ("Carga máxima", "600 kg"),
            ("Velocidad máx.", "65 km/h"),
            ("Caja de cambios", "5 velocidades"),
            ("Tanque", "12 L"),
        ],
    },
    {
        "nombre": "MTC 250",
        "slug": "mtc-250",
        "descripcion": "Equilibrio entre potencia y economía, pensado para comercio y reparto diario.",
        "tags": ["Comercio", "Reparto"],
        "orden": 1,
        "specs": [
            ("Motor", "250cc"),
            ("Carga máxima", "800 kg"),
            ("Velocidad máx.", "70 km/h"),
            ("Caja de cambios", "5 velocidades"),
            ("Tanque", "13 L"),
        ],
    },
    {
        "nombre": "MTC 300",
        "slug": "mtc-300",
        "descripcion": "Máxima potencia y resistencia para trabajo pesado en zona rural o urbana.",
        "tags": ["Trabajo pesado", "Rural"],
        "orden": 2,
        "specs": [
            ("Motor", "300cc"),
            ("Carga máxima", "1000 kg"),
            ("Velocidad máx.", "75 km/h"),
            ("Caja de cambios", "5 velocidades"),
            ("Tanque", "15 L"),
        ],
    },
]

CATEGORIAS_REPUESTOS = [
    ("Motor", "motor", "Pistones, cilindros, empaques y más"),
    ("Frenos y suspensión", "frenos-y-suspension", "Pastillas, discos, amortiguadores"),
    ("Eléctricos", "electricos", "Baterías, luces, arranque"),
    ("Carrocería y cabinas", "carroceria-y-cabinas", "Latonería, vidrios, estructura"),
]


def seed_data(apps, schema_editor):
    Motocarro = apps.get_model("catalog", "Motocarro")
    Spec = apps.get_model("catalog", "Spec")
    CategoriaRepuesto = apps.get_model("catalog", "CategoriaRepuesto")
    Repuesto = apps.get_model("catalog", "Repuesto")

    for data in MOTOCARROS:
        motocarro = Motocarro.objects.create(
            nombre=data["nombre"],
            slug=data["slug"],
            descripcion=data["descripcion"],
            tags=data["tags"],
            orden=data["orden"],
        )
        for i, (label, value) in enumerate(data["specs"]):
            Spec.objects.create(motocarro=motocarro, label=label, value=value, orden=i)

    for orden, (nombre, slug, desc) in enumerate(CATEGORIAS_REPUESTOS):
        categoria = CategoriaRepuesto.objects.create(nombre=nombre, slug=slug)
        Repuesto.objects.create(
            nombre=nombre, slug=slug, descripcion=desc, categoria=categoria, orden=orden
        )


def remove_data(apps, schema_editor):
    apps.get_model("catalog", "Motocarro").objects.all().delete()
    apps.get_model("catalog", "Repuesto").objects.all().delete()
    apps.get_model("catalog", "CategoriaRepuesto").objects.all().delete()


class Migration(migrations.Migration):
    dependencies = [("catalog", "0001_initial")]
    operations = [migrations.RunPython(seed_data, remove_data)]
