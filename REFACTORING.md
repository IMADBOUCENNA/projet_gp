# Refactoring: Réduction du Couplage Fort

## Résumé des changements

Ce refactoring réduit significativement le couplage fort dans le projet en centralisant la logique métier et les vérifications de permissions.

---

## 📋 Fichiers créés

### 1. `accounts/services.py` (NOUVEAU)
**Services centralisés pour la gestion des rôles et utilisateurs.**

Classes:
- **`RoleService`** - Vérifications de rôles centralisées
  - `is_role(user, role_name)` - Vérification générique
  - `is_doyen(user)`, `is_etudiant(user)`, `is_etablissement(user)`, `is_chef_service(user)`
  - `get_user_role(user)` - Récupérer le rôle
  - `get_role_display(user)` - Afficher le rôle

- **`UserCreationService`** - Création sécurisée d'utilisateurs
  - `create_user_with_profile()` - User + Profile
  - `create_student()` - Étudiant complet
  - `create_etablissement()`, `create_chef_service()`, `create_doyen()`

- **`StageService`** - Opérations liées aux stages
  - `get_etablissement_stages()` - Stages d'un établissement
  - `get_stage_stats()` - Statistiques (total, disponibles, etc.)

### 2. `accounts/decorators.py` (NOUVEAU)
**Decorators pour le contrôle d'accès basé sur les rôles (RBAC).**

Decorators:
- `@require_role(*allowed_roles)` - Vérifier plusieurs rôles
- `@require_doyen` - Réservé Doyen
- `@require_etablissement` - Réservé Établissement
- `@require_chef_service` - Réservé Chef de Service
- `@require_etudiant` - Réservé Étudiant

Utilisation:
```python
@login_required
@require_etablissement
def stage_list(request):
    # Code...
```

---

## 📝 Fichiers modifiés

### 1. `accounts/views.py` - REFACTORISÉ
**Avant:**
```python
def create_etablissement(request):
    if request.user.profile.role != Role.DOYEN:  # ❌ Vérification manuelle
        return redirect("login")
    user = User.objects.create_user(...)
    user.profile.role = Role.ETABLISSEMENT
    user.profile.save()
```

**Après:**
```python
@login_required
@require_doyen  # ✅ Utilise decorator
def create_etablissement(request):
    username = request.POST.get("username")
    password = request.POST.get("password")
    user, created = UserCreationService.create_etablissement(username, password)
    # ✅ Utilise service centralisé
```

**Bénéfices:**
- Plus de vérifications `user.profile.role` répétées
- Logique de création dans un service
- Tests plus faciles (dépendances injectées)

### 2. `dashboard/views.py` - REFACTORISÉ
**Avant:**
```python
def dashboard_doyen(request):
    if request.user.profile.role != Role.DOYEN:  # ❌ Répété
        return redirect("login")
    # logique métier mélangée
```

**Après:**
```python
@login_required
@require_doyen  # ✅ Decorator
def dashboard_doyen(request):
    # Logique métier claire
```

### 3. `stages/views.py` - REFACTORISÉ
**Avant:**
```python
def _is_etablissement(user):  # ❌ Fonction locale dupliquée
    try:
        return user.profile.role == Role.ETABLISSEMENT
    except Exception:
        return False

def stage_list(request):
    if not _is_etablissement(request.user):
        return redirect("login")
```

**Après:**
```python
@login_required
@require_etablissement  # ✅ Decorator centralisé
def stage_list(request):
    # Code...
```

---

## 🎯 Améliorations clés

| Aspect | Avant | Après |
|--------|-------|-------|
| **Vérifications de rôles** | Répétées dans chaque vue | Centralisées dans `RoleService` |
| **Création d'utilisateurs** | Logique éparpillée | Service unique `UserCreationService` |
| **Permissions** | Vérifications manuelles | Decorators `@require_role` |
| **Code dupliqué** | `_is_etablissement()` partout | Éliminé |
| **Tests unitaires** | Difficiles (couplage fort) | Faciles (services isolés) |
| **Maintenance** | Modifier rôles = chercher partout | Modifier un service |

---

## 📊 Métriques de couplage

### Avant le refactoring:
- 5+ occurrences de `user.profile.role` dans views
- 3+ functions `_is_role()` définies localement
- Logique métier mélangée à la logique HTTP

### Après le refactoring:
- 0 vérifications de rôles directes dans views
- Centralisées dans 2 fichiers (`services.py`, `decorators.py`)
- Séparation claire des responsabilités

---

## 🚀 Utilisation

### Créer un utilisateur
```python
from accounts.services import UserCreationService

# Étudiant
user, student, created = UserCreationService.create_student(
    "student001", "password123", "student@example.com",
    student_data={"first_name": "John", "last_name": "Doe"}
)

# Établissement
user, created = UserCreationService.create_etablissement(
    "epsp001", "password123"
)
```

### Vérifier rôles
```python
from accounts.services import RoleService

if RoleService.is_doyen(request.user):
    # Action Doyen uniquement
```

### Protéger une vue
```python
from accounts.decorators import require_etablissement

@login_required
@require_etablissement
def my_view(request):
    # Accès garanti au rôle Établissement
```

---

## ✅ Tests réalisés

- ✅ `python manage.py check` - No issues
- ✅ Imports corrects (pas de circular imports)
- ✅ Decorators appliqués correctement
- ✅ Services accessibles depuis les views

---

## 🔄 Migration du code existant

Si vous avez du code ancien utilisant `user.profile.role`, remplacez par:

```python
# ❌ Ancien
if user.profile.role == Role.DOYEN:

# ✅ Nouveau
from accounts.services import RoleService
if RoleService.is_doyen(user):
```

---

## 📋 Prochaines étapes (optionnel)

1. **Tests unitaires** - Créer tests pour les services
2. **Permissions granulaires** - Ajouter permissions Django
3. **Modèles dédiés** - Créer `Establishment`, `Doyen` au lieu d'utiliser User
4. **Cache rôles** - Cache le rôle sur request.user pour performance

---

## 📞 Support

Toute question sur le refactoring ? Consultez:
- `accounts/services.py` - Documentation complète des services
- `accounts/decorators.py` - Exemples de decorators
