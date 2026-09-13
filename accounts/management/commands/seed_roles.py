from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Cria grupos e permissões iniciais para Administrador, Supervisor e Motorista."

    def handle(self, *args, **options):
        user_model = get_user_model()

        administrator_group, _ = Group.objects.get_or_create(name="Administrador")
        supervisor_group, _ = Group.objects.get_or_create(name="Supervisor")
        driver_group, _ = Group.objects.get_or_create(name="Motorista")

        all_permissions = Permission.objects.all()
        administrator_group.permissions.set(all_permissions)

        supervisor_permissions = Permission.objects.filter(
            content_type__app_label__in=["operations", "accounts"],
            codename__regex=r"^(add|change|view|delete)_",
        ).exclude(content_type__app_label="accounts", codename__in=["delete_user"])
        supervisor_group.permissions.set(supervisor_permissions)

        driver_permissions = Permission.objects.filter(
            content_type__app_label__in=["operations"],
            codename__regex=r"^view_",
        )
        driver_group.permissions.set(driver_permissions)

        self.stdout.write(self.style.SUCCESS("Grupos e permissões iniciais configurados com sucesso."))
        self.stdout.write(
            f"- Administrador: {administrator_group.permissions.count()} permissões\n"
            f"- Supervisor: {supervisor_group.permissions.count()} permissões\n"
            f"- Motorista: {driver_group.permissions.count()} permissões"
        )
