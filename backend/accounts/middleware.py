from django.shortcuts import redirect
from .models import Role

class RoleRequiredMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            # sécurité : empêcher un étudiant d'aller sur dashboard doyen
            url = request.path

            if "dashboard_doyen" in url and request.user.profile.role != Role.DOYEN:
                return redirect("no_permission")

        return self.get_response(request)
