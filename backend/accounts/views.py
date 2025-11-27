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
@require_doyen
def create_student(request):
    """Create a single student or bulk import from CSV."""
    if request.method == "POST":
        # Case 1: CSV import
        if request.FILES.get("csv_file"):
            csv_file = request.FILES["csv_file"]
            decoded = csv_file.read().decode("utf-8")
            reader = csv.DictReader(io.StringIO(decoded))
            created = 0
            skipped = 0
            errors = []
            for i, row in enumerate(reader, start=1):
                # Expected columns: student_id, first_name, last_name, year, email, phone, dateofbirth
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
                password = student_id  # Default: use student_id as password

                if User.objects.filter(username=username).exists():
                    skipped += 1
                    errors.append(f"Ligne {i}: username {username} existe")
                    continue

                try:
                    # Parse date
                    dob = None
                    if dob_raw:
                        for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
                            try:
                                dob = datetime.strptime(dob_raw, fmt).date()
                                break
                            except Exception:
                                dob = None

                    student_data = {
                        "student_id": student_id,
                        "first_name": first_name,
                        "last_name": last_name,
                        "year": year or "",
                        "email": email or "",
                        "phone": phone or "",
                        "date_of_birth": dob,
                    }

                    # Use centralized service
                    user, student, user_created = UserCreationService.create_student(
                        username, password, email, student_data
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
                for err in errors[:10]:
                    messages.error(request, err)
            return redirect("dashboard_doyen")

        # Case 2: Single student creation
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "").strip()
        student_id = request.POST.get("student_id", "").strip()
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()
        year = request.POST.get("year", "").strip()
        email = request.POST.get("email", "").strip()
        phone = request.POST.get("phone", "").strip()
        dob_raw = request.POST.get("date_of_birth", "").strip()

        # Validate required fields
        if not username or not password:
            messages.error(request, "Nom d'utilisateur et mot de passe sont requis.")
            return render(request, "accounts/create_student.html")

        if not first_name or not last_name:
            messages.error(request, "Prénom et nom sont requis.")
            return render(request, "accounts/create_student.html")

        # Check if username already exists
        if User.objects.filter(username=username).exists():
            messages.error(request, "Ce nom d'utilisateur existe déjà.")
            return render(request, "accounts/create_student.html")

        # Check if student_id already exists
        final_student_id = student_id or username
        if Student.objects.filter(student_id=final_student_id).exists():
            messages.error(request, f"Le student_id '{final_student_id}' existe déjà.")
            return render(request, "accounts/create_student.html")

        # Parse date
        dob = None
        if dob_raw:
            try:
                dob = datetime.strptime(dob_raw, "%Y-%m-%d").date()
            except Exception as e:
                messages.error(request, f"Format de date invalide: {e}")
                return render(request, "accounts/create_student.html")

        try:
            student_data = {
                "student_id": final_student_id,
                "first_name": first_name,
                "last_name": last_name,
                "year": year or "",
                "email": email or "",
                "phone": phone or "",
                "date_of_birth": dob,
            }

            # Use centralized service
            user, student, user_created = UserCreationService.create_student(
                username, password, email, student_data
            )
            messages.success(request, "Étudiant créé avec succès !")
            return redirect("dashboard_doyen")
        except IntegrityError as e:
            messages.error(request, f"Erreur lors de la création: {str(e)[:100]}")
            return render(request, "accounts/create_student.html")
        except Exception as e:
            messages.error(request, f"Erreur inattendue: {str(e)[:100]}")
            return render(request, "accounts/create_student.html")

    return render(request, "accounts/create_student.html")


@login_required
@require_doyen
def create_etablissement(request):
    """Create an Établissement account (by Doyen only)."""
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Ce nom d'utilisateur existe déjà.")
            return render(request, "accounts/create_etablissement.html")

        try:
            user, created = UserCreationService.create_etablissement(username, password)
            messages.success(request, "Établissement créé avec succès !")
            return redirect("dashboard_doyen")
        except IntegrityError:
            messages.error(request, "Erreur lors de la création de l'établissement.")
            return render(request, "accounts/create_etablissement.html")

    return render(request, "accounts/create_etablissement.html")


@login_required
@require_etablissement
def create_chef_service(request):
    """Create a Chef de Service account (by Établissement only)."""
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Ce nom d'utilisateur existe déjà.")
            return render(request, "accounts/create_chef_service.html")

        try:
            user, created = UserCreationService.create_chef_service(username, password)
            messages.success(request, "Chef de service créé avec succès !")
            return redirect("dashboard_etablissement")
        except IntegrityError:
            messages.error(request, "Erreur lors de la création du chef de service.")
            return render(request, "accounts/create_chef_service.html")

    return render(request, "accounts/create_chef_service.html")
