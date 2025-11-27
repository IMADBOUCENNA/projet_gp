"""
Decorators for role-based access control in views.
Reduces code duplication and centralizes permission checks.
"""

from functools import wraps
from django.shortcuts import redirect
from .services import RoleService
from .models import Role


def require_role(*allowed_roles):
    """
    Decorator to restrict view access to specific roles.

    Usage:
        @require_role(Role.ETABLISSEMENT)
        def my_view(request):
            ...

        @require_role(Role.DOYEN, Role.ESTABLISSEMENT)
        def another_view(request):
            ...
    """

    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect("login")

            user_role = RoleService.get_user_role(request.user)
            if user_role not in allowed_roles:
                return redirect("login")

            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator


def require_doyen(view_func):
    """Decorator: require Doyen role."""

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not RoleService.is_doyen(request.user):
            return redirect("login")
        return view_func(request, *args, **kwargs)

    return wrapper


def require_etablissement(view_func):
    """Decorator: require Établissement role."""

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not RoleService.is_etablissement(request.user):
            return redirect("login")
        return view_func(request, *args, **kwargs)

    return wrapper


def require_chef_service(view_func):
    """Decorator: require Chef de Service role."""

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not RoleService.is_chef_service(request.user):
            return redirect("login")
        return view_func(request, *args, **kwargs)

    return wrapper


def require_etudiant(view_func):
    """Decorator: require Étudiant role."""

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not RoleService.is_etudiant(request.user):
            return redirect("login")
        return view_func(request, *args, **kwargs)

    return wrapper
