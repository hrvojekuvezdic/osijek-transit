from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.
class CustomUser(AbstractUser):
    class UserRole(models.TextChoices):
        PASSENGER = 'PASSENGER', 'Putnik'
        DRIVER = 'DRIVER', 'Vozač'
        ADMIN = 'ADMIN', 'Administrator'

    role = models.CharField(
        max_length=20,
        choices=UserRole.choices,
        default=UserRole.PASSENGER,
    )

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"