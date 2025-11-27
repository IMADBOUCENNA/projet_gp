from django.urls import path
from . import views

urlpatterns = [
    path("list/", views.stage_list, name="stages_list"),
    path("create/", views.stage_create, name="stage_create"),
    path("edit/<int:pk>/", views.stage_edit, name="stage_edit"),
    path("delete/<int:pk>/", views.stage_delete, name="stage_delete"),
    path("services/", views.service_list, name="services_list"),
    path("services/create/", views.service_create, name="service_create"),
]
