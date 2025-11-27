from django.contrib import admin
from django.urls import path, include
from dashboard import views as dash
from django.urls import include

urlpatterns = [
    path("admin/", admin.site.urls),
    # Auth + User accounts
    path("accounts/", include("accounts.urls")),
    # Dashboards
    path("dashboard-doyen/", dash.dashboard_doyen, name="dashboard_doyen"),
    path("dashboard-etudiant/", dash.dashboard_etudiant, name="dashboard_etudiant"),
    path(
        "dashboard-etablissement/",
        dash.dashboard_etablissement,
        name="dashboard_etablissement",
    ),
    path(
        "dashboard-chef-service/",
        dash.dashboard_chef_service,
        name="dashboard_chef_service",
    ),
    # Etudiants management
    path("etudiants/", include("etudiants.urls")),
    # Stages management
    path("stages/", include("stages.urls")),
    # path("", dash.home, name="home"),
]
