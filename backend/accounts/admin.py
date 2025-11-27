from django.contrib import admin
from django.contrib.auth.models import User
from .models import Profile, Role
from stages.models import Stage, Service


# Inline pour afficher les profils directement dans la page User
class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    verbose_name_plural = "Profil"


# Personnalisation de l'admin pour User
class UserAdmin(admin.ModelAdmin):
    inlines = (ProfileInline,)
    list_display = ("username", "email", "get_role", "is_staff", "is_active")
    list_filter = ("is_staff", "is_active", "profile__role")
    search_fields = ("username", "email", "profile__role")

    # Pour afficher le rôle directement
    def get_role(self, obj):
        return obj.profile.role

    get_role.short_description = "Rôle"


# On remplace l’admin par défaut de User
admin.site.unregister(User)
admin.site.register(User, UserAdmin)


# Optionnel : si vous voulez aussi un admin séparé pour Profile
@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "telephone", "adresse")
    list_filter = ("role",)
    search_fields = ("user__username", "role", "telephone", "adresse")


# Register Stage and Service for admin
@admin.register(Stage)
class StageAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "etablissement",
        "service",
        "status",
        "student",
        "created_at",
    )
    list_filter = ("status", "etablissement", "service", "created_at")
    search_fields = ("title", "description", "domain", "etablissement__username")
    date_hierarchy = "created_at"
    readonly_fields = ("created_at", "updated_at")


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "etablissement", "manager", "description")
    list_filter = ("etablissement",)
    search_fields = (
        "name",
        "description",
        "etablissement__username",
        "manager__username",
    )
