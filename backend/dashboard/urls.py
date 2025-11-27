from django.urls import path
from . import views

urlpatterns = [
    path("doyen/", views.dashboard_doyen, name="dashboard_doyen"),
    path("etudiant/", views.dashboard_etudiant, name="dashboard_etudiant"),
    path("etablissement/", views.dashboard_etablissement, name="dashboard_etablissement"),
    path("chef-service/", views.dashboard_chef_service, name="dashboard_chef_service"),
]
