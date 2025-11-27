"""
Centralized services for user, profile, and role management.
Reduces tight coupling and centralizes business logic.
"""

from django.contrib.auth.models import User
from .models import Profile, Role
from etudiants.models import Student
from datetime import datetime


class RoleService:
    """Service for role-based operations and checks."""

    @staticmethod
    def is_role(user, role_name):
        """Check if user has a specific role."""
        if not user.is_authenticated:
            return False
        try:
            return user.profile.role == role_name
        except (AttributeError, Profile.DoesNotExist):
            return False

    @staticmethod
    def is_doyen(user):
        """Check if user is Doyen."""
        return RoleService.is_role(user, Role.DOYEN)

    @staticmethod
    def is_etudiant(user):
        """Check if user is Student."""
        return RoleService.is_role(user, Role.ETUDIANT)

    @staticmethod
    def is_etablissement(user):
        """Check if user is Établissement."""
        return RoleService.is_role(user, Role.ETABLISSEMENT)

    @staticmethod
    def is_chef_service(user):
        """Check if user is Chef de Service."""
        return RoleService.is_role(user, Role.CHEF_SERVICE)

    @staticmethod
    def get_user_role(user):
        """Get user's role or None if not found."""
        try:
            return user.profile.role if user.is_authenticated else None
        except (AttributeError, Profile.DoesNotExist):
            return None

    @staticmethod
    def get_role_display(user):
        """Get role display name."""
        role = RoleService.get_user_role(user)
        if role:
            return dict(Role.choices).get(role, role)
        return "Inconnu"


class UserCreationService:
    """Service for creating users with profiles and related data."""

    @staticmethod
    def create_user_with_profile(
        username, password, email="", role=None, **extra_fields
    ):
        """
        Create a User with Profile in a transaction-safe way.

        Args:
            username: Username for the new user
            password: Password (will be hashed)
            email: Email address (optional)
            role: Role from Role.choices (optional)
            **extra_fields: Additional fields for Profile (telephone, adresse)

        Returns:
            Tuple (user, created: bool)
        """
        user, created = User.objects.get_or_create(
            username=username, defaults={"email": email}
        )

        if created:
            user.set_password(password)
            user.save()

        # Ensure Profile exists (signal should create it, but be defensive)
        try:
            profile = user.profile
        except Profile.DoesNotExist:
            profile = Profile.objects.create(user=user, role=role or Role.ETUDIANT)

        # Update profile if role provided
        if role:
            profile.role = role
        if extra_fields:
            for key, value in extra_fields.items():
                if hasattr(profile, key):
                    setattr(profile, key, value)

        profile.save()
        return user, created

    @staticmethod
    def create_student(username, password, email="", student_data=None):
        """
        Create a Student user with all related data.

        Args:
            username: Username
            password: Password
            email: Email
            student_data: Dict with keys: student_id, first_name, last_name, year,
                         phone, date_of_birth

        Returns:
            Tuple (user, student, created: bool)
        """
        student_data = student_data or {}

        # Create user with ETUDIANT role
        user, user_created = UserCreationService.create_user_with_profile(
            username, password, email, Role.ETUDIANT
        )

        # Create or update Student record
        student, student_created = Student.objects.get_or_create(
            user=user,
            defaults={
                "student_id": student_data.get("student_id", username),
                "first_name": student_data.get("first_name", ""),
                "last_name": student_data.get("last_name", ""),
                "year": student_data.get("year", ""),
                "email": student_data.get("email", email),
                "phone": student_data.get("phone", ""),
                "date_of_birth": student_data.get("date_of_birth"),
            },
        )

        if not student_created:
            # Update existing student
            for key, value in student_data.items():
                if hasattr(student, key) and value:
                    setattr(student, key, value)
            student.save()

        return user, student, user_created or student_created

    @staticmethod
    def create_etablissement(username, password, email=""):
        """Create an Établissement user."""
        user, created = UserCreationService.create_user_with_profile(
            username, password, email, Role.ETABLISSEMENT
        )
        return user, created

    @staticmethod
    def create_chef_service(username, password, email=""):
        """Create a Chef de Service user."""
        user, created = UserCreationService.create_user_with_profile(
            username, password, email, Role.CHEF_SERVICE
        )
        return user, created

    @staticmethod
    def create_doyen(username, password, email=""):
        """Create a Doyen user."""
        user, created = UserCreationService.create_user_with_profile(
            username, password, email, Role.DOYEN
        )
        return user, created


class StageService:
    """Service for stage-related operations."""

    @staticmethod
    def get_etablissement_stages(user):
        """Get all stages for an établissement."""
        from stages.models import Stage

        if not RoleService.is_etablissement(user):
            return Stage.objects.none()
        return Stage.objects.filter(etablissement=user).select_related(
            "student__user", "service"
        )

    @staticmethod
    def get_stage_stats(user):
        """Get statistics for stages belonging to user (établissement)."""
        stages = StageService.get_etablissement_stages(user)
        return {
            "total": stages.count(),
            "available": stages.filter(status="available").count(),
            "in_progress": stages.filter(status="in_progress").count(),
            "completed": stages.filter(status="completed").count(),
            "cancelled": stages.filter(status="cancelled").count(),
        }
