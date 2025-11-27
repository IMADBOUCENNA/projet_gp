from django.contrib import admin
from django.contrib.auth.models import User
from .models import Profile, Role

# Inline pour afficher les profils directement dans la page User
class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    verbose_name_plural = 'Profil'

# Personnalisation de l'admin pour User
class UserAdmin(admin.ModelAdmin):
    inlines = (ProfileInline,)
    list_display = ('username', 'email', 'get_role', 'is_staff', 'is_active')
    list_filter = ('is_staff', 'is_active', 'profile__role')
    search_fields = ('username', 'email', 'profile__role')

    # Pour afficher le rôle directement
    def get_role(self, obj):
        return obj.profile.role
    get_role.short_description = 'Rôle'

# On remplace l’admin par défaut de User
admin.site.unregister(User)
admin.site.register(User, UserAdmin)

# Optionnel : si vous voulez aussi un admin séparé pour Profile
@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'telephone', 'adresse')
    list_filter = ('role',)
    search_fields = ('user__username', 'role', 'telephone', 'adresse')
