from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Profile, Role

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        # Si l'utilisateur est superuser = DOYEN automatiquement
        role = Role.DOYEN if instance.is_superuser else Role.ETUDIANT

        Profile.objects.create(user=instance, role=role)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    try:
        instance.profile.save()
    except Profile.DoesNotExist:
        # Si le profil n'existe pas encore (cas rare)
        Profile.objects.create(user=instance, role=Role.ETUDIANT)
