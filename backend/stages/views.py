from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from accounts.models import Role
from .models import Stage
from .models import Service
from django.core.paginator import Paginator


def _is_etablissement(user):
    try:
        return user.profile.role == Role.ETABLISSEMENT
    except Exception:
        return False


@login_required
def stage_list(request):
    if not _is_etablissement(request.user):
        return redirect("login")

    # Afficher uniquement les stages de cet établissement
    qs = (
        Stage.objects.filter(etablissement=request.user)
        .select_related("student__user")
        .all()
    )

    # Filtres
    status = request.GET.get("status")
    domain = request.GET.get("domain")
    q = request.GET.get("q")

    if status:
        qs = qs.filter(status=status)

    if domain:
        qs = qs.filter(domain__icontains=domain)

    if q:
        qs = qs.filter(title__icontains=q) | qs.filter(description__icontains=q)

    # Pagination
    paginator = Paginator(qs, 15)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        "stages/list.html",
        {
            "page_obj": page_obj,
            "status": status,
            "domain": domain,
            "q": q,
            "statuses": Stage.STATUS_CHOICES,
            "services": Service.objects.filter(etablissement=request.user),
        },
    )


@login_required
def stage_create(request):
    if not _is_etablissement(request.user):
        return redirect("login")

    if request.method == "POST":
        title = request.POST.get("title")
        description = request.POST.get("description")
        domain = request.POST.get("domain")
        duration = request.POST.get("duration")
        start_date = request.POST.get("start_date")
        end_date = request.POST.get("end_date")
        status = request.POST.get("status", "available")

        service_id = request.POST.get("service")

        if not title or not description:
            messages.error(request, "Titre et description requis.")
            return render(request, "stages/form.html")

        service_obj = None
        if service_id:
            try:
                service_obj = Service.objects.get(
                    pk=service_id, etablissement=request.user
                )
            except Service.DoesNotExist:
                service_obj = None

        Stage.objects.create(
            etablissement=request.user,
            title=title,
            description=description,
            domain=domain or "",
            duration=duration or "",
            start_date=start_date or None,
            end_date=end_date or None,
            status=status,
            service=service_obj,
        )
        messages.success(request, "Stage créé avec succès.")
        return redirect("stages_list")

    return render(
        request,
        "stages/form.html",
        {
            "statuses": Stage.STATUS_CHOICES,
            "services": Service.objects.filter(etablissement=request.user),
        },
    )


@login_required
def stage_edit(request, pk):
    if not _is_etablissement(request.user):
        return redirect("login")

    stage = get_object_or_404(Stage, pk=pk, etablissement=request.user)

    if request.method == "POST":
        stage.title = request.POST.get("title") or stage.title
        stage.description = request.POST.get("description") or stage.description
        stage.domain = request.POST.get("domain") or stage.domain
        stage.duration = request.POST.get("duration") or stage.duration
        stage.status = request.POST.get("status") or stage.status
        service_id = request.POST.get("service")
        if service_id:
            try:
                srv = Service.objects.get(pk=service_id, etablissement=request.user)
                stage.service = srv
            except Service.DoesNotExist:
                stage.service = None
        else:
            stage.service = None

        start_date = request.POST.get("start_date")
        end_date = request.POST.get("end_date")

        if start_date:
            stage.start_date = start_date
        if end_date:
            stage.end_date = end_date

        stage.save()
        messages.success(request, "Stage mis à jour.")
        return redirect("stages_list")

    return render(
        request,
        "stages/form.html",
        {
            "stage": stage,
            "statuses": Stage.STATUS_CHOICES,
            "services": Service.objects.filter(etablissement=request.user),
        },
    )


@login_required
def service_list(request):
    if not _is_etablissement(request.user):
        return redirect("login")

    qs = Service.objects.filter(etablissement=request.user)
    return render(request, "stages/services_list.html", {"services": qs})


@login_required
def service_create(request):
    """Create a service for this etablissement. Optionally create a manager user (chef de service)."""
    if not _is_etablissement(request.user):
        return redirect("login")

    if request.method == "POST":
        name = request.POST.get("name")
        description = request.POST.get("description")

        if not name:
            messages.error(request, "Le nom du service est requis.")
            return render(request, "stages/service_form.html")

        svc = Service.objects.create(
            etablissement=request.user, name=name, description=description or ""
        )

        # Optionally create manager account
        create_mgr = request.POST.get("create_manager")
        if create_mgr:
            mgr_username = request.POST.get("mgr_username")
            mgr_email = request.POST.get("mgr_email")
            mgr_password = request.POST.get("mgr_password")
            if mgr_username and mgr_password:
                from django.contrib.auth.models import User

                user, created = User.objects.get_or_create(
                    username=mgr_username, defaults={"email": mgr_email or ""}
                )
                if created:
                    user.set_password(mgr_password)
                    user.save()
                # set role to CHEF_SERVICE
                try:
                    user.profile.role = Role.CHEF_SERVICE
                    user.profile.save()
                except Exception:
                    pass
                svc.manager = user
                svc.save()

        messages.success(request, "Service créé.")
        return redirect("services_list")

    return render(request, "stages/service_form.html")


@login_required
def stage_delete(request, pk):
    if not _is_etablissement(request.user):
        return redirect("login")

    stage = get_object_or_404(Stage, pk=pk, etablissement=request.user)

    if request.method == "POST":
        stage.delete()
        messages.success(request, "Stage supprimé.")
        return redirect("stages_list")

    return render(request, "stages/confirm_delete.html", {"stage": stage})
