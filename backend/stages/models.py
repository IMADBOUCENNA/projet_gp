from django.db import models
from django.contrib.auth.models import User
from etudiants.models import Student


class Stage(models.Model):
    STATUS_CHOICES = [
        ("available", "Disponible"),
        ("in_progress", "En cours"),
        ("completed", "Terminé"),
        ("cancelled", "Annulé"),
    ]

    etablissement = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="stages"
    )
    # Service association (optionnel) - a stage belongs to a service of the etablissement
    service = models.ForeignKey(
        "Service",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="stages",
    )
    title = models.CharField(max_length=255)
    description = models.TextField()
    domain = models.CharField(max_length=100, blank=True)  # domaine/spécialité
    duration = models.CharField(max_length=50, blank=True)  # ex: "3 mois"
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="available"
    )
    student = models.ForeignKey(
        Student, on_delete=models.SET_NULL, null=True, blank=True, related_name="stages"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} ({self.etablissement.username})"

    class Meta:
        ordering = ["-created_at"]


class Service(models.Model):
    """A service within an établissement. Optionally associated with a user (chef de service)."""

    etablissement = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="services"
    )
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    manager = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="managed_services",
    )

    def __str__(self) -> str:
        return f"{self.name} ({self.etablissement.username})"

    class Meta:
        ordering = ["name"]
