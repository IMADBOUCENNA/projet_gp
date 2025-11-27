from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from accounts.models import Profile, Role
from django.shortcuts import redirect


@login_required
def dashboard_etudiant(request):
    return render(request, "dashboard/etudiant.html")


@login_required
def dashboard_doyen(request):
    if request.user.profile.role != Role.DOYEN:
        return redirect("login")

    students = Profile.objects.filter(role=Role.ETUDIANT)

    # Statistiques
    total_students = students.count()
    students_in_stage = 0  # à remplacer après création modèle Stage
    students_no_stage = total_students - students_in_stage

    # Stats par année (exemple)
    year_labels = ["1ère Année", "2ème Année", "3ème Année"]
    year_counts = [23, 31, 18]  # Exemple fixe (à connecter avec modèle Student)

    context = {
        "total_students": total_students,
        "students_in_stage": students_in_stage,
        "students_no_stage": students_no_stage,
        "year_labels": year_labels,
        "year_counts": year_counts,
    }

    return render(request, "dashboard/doyen.html", context)


@login_required
def dashboard_etablissement(request):
    if request.user.profile.role != Role.ETABLISSEMENT:
        return redirect("login")

    from stages.models import Stage

    stages = Stage.objects.filter(etablissement=request.user)
    total_stages = stages.count()
    available_stages = stages.filter(status="available").count()
    in_progress_stages = stages.filter(status="in_progress").count()

    context = {
        "total_stages": total_stages,
        "available_stages": available_stages,
        "in_progress_stages": in_progress_stages,
    }

    return render(request, "dashboard/etablissement.html", context)


@login_required
def dashboard_chef_service(request):
    return render(request, "dashboard/chef_service.html")
