from django.urls import path
from . import views

urlpatterns = [
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),

    path("create-student/", views.create_student, name="create_student"),
    path("create-etablissement/", views.create_etablissement, name="create_etablissement"),
    path("create-chef-service/", views.create_chef_service, name="create_chef_service"),
]
