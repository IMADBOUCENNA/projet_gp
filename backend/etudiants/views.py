from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from accounts.models import Role
from .models import Student
from django.contrib.auth.models import User
from django.core.paginator import Paginator


def _is_doyen(user):
    try:
        return user.profile.role == Role.DOYEN
    except Exception:
        return False


@login_required
def student_list(request):
    if not _is_doyen(request.user):
        return redirect("login")

    qs = Student.objects.select_related("user").all().order_by("student_id")

    # Filters
    year = request.GET.get("year")
    stage = request.GET.get("stage")  # placeholder if you have a stage flag
    q = request.GET.get("q")

    if year:
        qs = qs.filter(year__icontains=year)

    if q:
        qs = (
            qs.filter(first_name__icontains=q)
            | qs.filter(last_name__icontains=q)
            | qs.filter(student_id__icontains=q)
            | qs.filter(email__icontains=q)
        )

    # Pagination
    paginator = Paginator(qs, 20)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(
        request, "etudiants/list.html", {"page_obj": page_obj, "year": year, "q": q}
    )


@login_required
def student_edit(request, pk):
    if not _is_doyen(request.user):
        return redirect("login")

    student = get_object_or_404(Student, pk=pk)

    if request.method == "POST":
        student.student_id = request.POST.get("student_id") or student.student_id
        student.first_name = request.POST.get("first_name") or student.first_name
        student.last_name = request.POST.get("last_name") or student.last_name
        student.year = request.POST.get("year") or student.year
        student.email = request.POST.get("email") or student.email
        student.phone = request.POST.get("phone") or student.phone
        dob = request.POST.get("date_of_birth")
        if dob:
            try:
                from datetime import datetime

                student.date_of_birth = datetime.strptime(dob, "%Y-%m-%d").date()
            except Exception:
                pass
        student.save()
        messages.success(request, "Étudiant mis à jour.")
        return redirect("students_list")

    return render(request, "etudiants/form.html", {"student": student})


@login_required
def student_delete(request, pk):
    if not _is_doyen(request.user):
        return redirect("login")

    student = get_object_or_404(Student, pk=pk)

    if request.method == "POST":
        # delete associated user as well
        try:
            user = student.user
            student.delete()
            user.delete()
            messages.success(request, "Étudiant supprimé.")
        except Exception:
            messages.error(request, "Impossible de supprimer l'étudiant.")
        return redirect("students_list")

    return render(request, "etudiants/confirm_delete.html", {"student": student})


from django.shortcuts import render

# Create your views here.
