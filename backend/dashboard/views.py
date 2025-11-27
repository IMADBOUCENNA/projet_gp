from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from accounts.models import Profile, Role
from accounts.services import RoleService, StageService
from accounts.decorators import require_doyen, require_etablissement


@login_required
def dashboard_etudiant(request):
    """Dashboard for Student role."""
    from etudiants.models import Student

    # Try to get student data if user has a student profile
    student = None
    try:
        student = request.user.student
    except Student.DoesNotExist:
        pass

    context = {"student": student}
    return render(request, "dashboard/etudiant.html", context)


@login_required
@require_doyen
def dashboard_doyen(request):
    """Dashboard for Doyen role."""
    students = Profile.objects.filter(role=Role.ETUDIANT)

    # Statistiques
    total_students = students.count()
    students_in_stage = 0  # TODO: Connect with Stage model
    students_no_stage = total_students - students_in_stage

    # Stats par année (example data)
    year_labels = ["1ère Année", "2ème Année", "3ème Année"]
    year_counts = [23, 31, 18]  # TODO: Connect with Student model

    context = {
        "total_students": total_students,
        "students_in_stage": students_in_stage,
        "students_no_stage": students_no_stage,
        "year_labels": year_labels,
        "year_counts": year_counts,
    }

    return render(request, "dashboard/doyen.html", context)


@login_required
@require_etablissement
def dashboard_etablissement(request):
    """Dashboard for Établissement role."""
    # Use centralized service for stats
    stats = StageService.get_stage_stats(request.user)

    context = {
        "total_stages": stats["total"],
        "available_stages": stats["available"],
        "in_progress_stages": stats["in_progress"],
    }

    return render(request, "dashboard/etablissement.html", context)


@login_required
def dashboard_chef_service(request):
    """Dashboard for Chef de Service role."""
    return render(request, "dashboard/chef_service.html")
