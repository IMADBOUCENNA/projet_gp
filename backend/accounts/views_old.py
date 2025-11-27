from django.contrib.auth import authenticate, login, logout
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from .models import Profile, Role
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .services import RoleService, UserCreationService
from .decorators import require_doyen, require_etablissement
import csv
import io
from datetime import datetime
from django.db import IntegrityError
from etudiants.models import Student


def login_view(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            # Use RoleService to get role
            role = RoleService.get_user_role(user)

            if role == Role.DOYEN:
                return redirect("dashboard_doyen")
            elif role == Role.ETUDIANT:
                return redirect("dashboard_etudiant")
            elif role == Role.ETABLISSEMENT:
                return redirect("dashboard_etablissement")
            elif role == Role.CHEF_SERVICE:
                return redirect("dashboard_chef_service")

        return render(
            request, "accounts/login.html", {"error": "Identifiants incorrects"}
        )

    return render(request, "accounts/login.html")


def logout_view(request):
    logout(request)
    return redirect("login")


# ----- Créations hiérarchiques -----


@login_required
def create_student(request):
    if request.user.profile.role != Role.DOYEN:
        return redirect("login")

    if request.method == "POST":
        # Cas 1: import CSV via champ file nommé 'csv_file'
        if request.FILES.get("csv_file"):
            csv_file = request.FILES["csv_file"]
            decoded = csv_file.read().decode("utf-8")
            reader = csv.DictReader(io.StringIO(decoded))
            created = 0
            skipped = 0
            errors = []
            for i, row in enumerate(reader, start=1):
                # Attendu: student_id, first_name, last_name, year, email, phone, dateofbirth
                student_id = (
                    row.get("student_id") or row.get("student id") or row.get("id")
                )
                first_name = row.get("first_name") or row.get("first name")
                last_name = row.get("last_name") or row.get("last name")
                year = row.get("year")
                email = row.get("email")
                phone = row.get("phone")
                dob_raw = (
                    row.get("dateofbirth")
                    or row.get("date_of_birth")
                    or row.get("dateofbirth")
                )

                if not student_id or not first_name or not last_name:
                    skipped += 1
                    errors.append(f"Ligne {i}: données manquantes")
                    continue

                username = student_id
                password = student_id  # défaut: utiliser student_id comme mot de passe (modifiez si désiré)

                if User.objects.filter(username=username).exists():
                    skipped += 1
                    errors.append(f"Ligne {i}: username {username} existe")
                    continue

                try:
                    user = User.objects.create_user(
                        username=username, password=password
                    )
                    # role via signal -> mettre à jour
                    user.profile.role = Role.ETUDIANT
                    user.profile.save()

                    # parse date
                    dob = None
                    if dob_raw:
                        for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
                            try:
                                dob = datetime.strptime(dob_raw, fmt).date()
                                break
                            except Exception:
                                dob = None

                    Student.objects.create(
                        user=user,
                        student_id=student_id,
                        first_name=first_name,
                        last_name=last_name,
                        year=year or "",
                        email=email or "",
                        phone=phone or "",
                        date_of_birth=dob,
                    )
                    created += 1
                except IntegrityError as e:
                    skipped += 1
                    errors.append(f"Ligne {i}: erreur base - {e}")
                except Exception as e:
                    skipped += 1
                    errors.append(f"Ligne {i}: {e}")

            messages.success(
                request, f"Import terminé: {created} créés, {skipped} ignorés"
            )
            if errors:
                # afficher quelques erreurs
                for err in errors[:10]:
                    messages.error(request, err)
            return redirect("dashboard_doyen")

        # Cas 2: création individuelle (formulaire)
        username = request.POST.get("username")
        password = request.POST.get("password")
        student_id = request.POST.get("student_id")
        first_name = request.POST.get("first_name")
        last_name = request.POST.get("last_name")
        year = request.POST.get("year")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        dob_raw = request.POST.get("date_of_birth")

        # Vérifications de base
        if User.objects.filter(username=username).exists():
            messages.error(request, "Ce nom d’utilisateur existe déjà.")
            return render(request, "accounts/create_student.html")

        # Création utilisateur
        user = User.objects.create_user(username=username, password=password)
        user.profile.role = Role.ETUDIANT
        user.profile.save()

        # parse date
        dob = None
        if dob_raw:
            try:
                dob = datetime.strptime(dob_raw, "%Y-%m-%d").date()
            except Exception:
                dob = None

        # créer Student lié
        try:
            Student.objects.create(
                user=user,
                student_id=student_id or username,
                first_name=first_name or "",
                last_name=last_name or "",
                year=year or "",
                email=email or "",
                phone=phone or "",
                date_of_birth=dob,
            )
        except IntegrityError:
            # si student_id unique déjà utilisé, supprimer user créé et informer
            user.delete()
            messages.error(
                request,
                "Le student_id existe déjà ou erreur lors de la création du profil étudiant.",
            )
            return render(request, "accounts/create_student.html")

        messages.success(request, "Étudiant créé avec succès !")
        return redirect("dashboard_doyen")

    return render(request, "accounts/create_student.html")


@login_required
def create_etablissement(request):
    if request.user.profile.role != Role.DOYEN:
        return redirect("login")

    if request.method == "POST":
        user = User.objects.create_user(
            username=request.POST["username"], password=request.POST["password"]
        )
        # Mettre à jour le rôle du profil créé par le signal
        user.profile.role = Role.ETABLISSEMENT
        user.profile.save()
        return redirect("dashboard_doyen")

    return render(request, "accounts/create_etablissement.html")


@login_required
def create_chef_service(request):
    if request.user.profile.role != Role.ETABLISSEMENT:
        return redirect("login")

    if request.method == "POST":
        user = User.objects.create_user(
            username=request.POST["username"], password=request.POST["password"]
        )
        # Mettre à jour le rôle du profil créé par le signal
        user.profile.role = Role.CHEF_SERVICE
        user.profile.save()
        return redirect("dashboard_etablissement")

    return render(request, "accounts/create_chef_service.html")
