from django.urls import path
from . import views

urlpatterns = [
    path("list/", views.student_list, name="students_list"),
    path("edit/<int:pk>/", views.student_edit, name="student_edit"),
    path("delete/<int:pk>/", views.student_delete, name="student_delete"),
]
