from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMINISTRATOR = "administrator", "Administrador"
        SUPERVISOR = "supervisor", "Supervisor"
        DRIVER = "driver", "Motorista"

    role = models.CharField(
        "perfil",
        max_length=20,
        choices=Role.choices,
        default=Role.SUPERVISOR,
    )
    phone_number = models.CharField("telefone", max_length=20, blank=True)
    must_change_password = models.BooleanField("trocar senha no primeiro acesso", default=True)

    class Meta:
        verbose_name = "usuário"
        verbose_name_plural = "usuários"

    def __str__(self):
        full_name = self.get_full_name().strip()
        return full_name or self.username
