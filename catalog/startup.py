from django.db import OperationalError, ProgrammingError

ADMIN_USERNAME = "Administrador"
ADMIN_PASSWORD = "Ct2010**"


def ensure_default_admin():
    from django.contrib.auth import get_user_model

    User = get_user_model()
    try:
        admin, _ = User.objects.get_or_create(
            username=ADMIN_USERNAME,
            defaults={"is_staff": True, "is_superuser": True},
        )
        admin.is_staff = True
        admin.is_superuser = True
        admin.set_password(ADMIN_PASSWORD)
        admin.save()
    except (OperationalError, ProgrammingError):
        pass
