from django.db import models
from django.contrib.auth.models import User

class Role(models.TextChoices):
    DOYEN = "doyen", "Doyen"
    ETUDIANT = "etudiant", "Étudiant"
    ETABLISSEMENT = "etablissement", "Établissement"
    CHEF_SERVICE = "chef_service", "Chef de service"

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=30, choices=Role.choices)

    # Exemple d’info supplémentaire
    telephone = models.CharField(max_length=20, blank=True)
    adresse = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"{self.user.username} ({self.role})"
