"""HTML views for authentication and user management."""
from django.contrib import messages
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from common.permissions import ADMIN_ONLY, role_required

from .forms import LoginForm, PasswordChangeForm, UserForm
from .models import User


@require_http_methods(["GET", "POST"])
def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard:index")

    form = LoginForm(request.POST or None, request=request)
    if request.method == "POST" and form.is_valid():
        login(request, form.user)
        messages.success(request, f"Welcome back, {form.user.full_name}!")
        return redirect(request.GET.get("next") or reverse("dashboard:index"))
    return render(request, "accounts/login.html", {"form": form})


@login_required
def logout_view(request):
    name = request.user.full_name
    logout(request)
    messages.info(request, f"You have been logged out, {name}.")
    return redirect("accounts:login")


@login_required
def profile_view(request):
    return render(request, "accounts/profile.html", {"profile_user": request.user})


@login_required
@require_http_methods(["GET", "POST"])
def change_password_view(request):
    form = PasswordChangeForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        request.user.set_password(form.cleaned_data["new_password"])
        request.user.password_changed_at = timezone.now()
        request.user.save(update_fields=["password", "password_changed_at"])
        update_session_auth_hash(request, request.user)
        messages.success(request, "Password updated successfully.")
        return redirect("accounts:profile")
    return render(request, "accounts/change_password.html", {"form": form})


# --------------------------------------------------------------------------- #
# User management (Super Admin only)
# --------------------------------------------------------------------------- #
@role_required(*ADMIN_ONLY)
def user_list(request):
    query = request.GET.get("q", "").strip()
    users = User.objects.select_related("department").all()
    if query:
        users = users.filter(
            username__icontains=query,
        ) | users.filter(
            email__icontains=query,
        ) | users.filter(
            employee_id__icontains=query,
        )
    return render(request, "accounts/user_list.html", {
        "users": users.order_by("first_name"),
        "query": query,
    })


@role_required(*ADMIN_ONLY)
@require_http_methods(["GET", "POST"])
def user_create(request):
    form = UserForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        if not form.cleaned_data.get("password"):
            form.add_error("password", "Password is required for a new user.")
        else:
            user = form.save()
            messages.success(request, f"User {user.full_name} created.")
            return redirect("accounts:user_list")
    return render(request, "accounts/user_form.html",
                  {"form": form, "action": "Create"})


@role_required(*ADMIN_ONLY)
@require_http_methods(["GET", "POST"])
def user_edit(request, pk):
    user = get_object_or_404(User, pk=pk)
    form = UserForm(request.POST or None, request.FILES or None, instance=user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"User {user.full_name} updated.")
        return redirect("accounts:user_list")
    return render(request, "accounts/user_form.html",
                  {"form": form, "action": "Edit", "user_obj": user})


@role_required(*ADMIN_ONLY)
def user_toggle(request, pk):
    user = get_object_or_404(User, pk=pk)
    user.is_active = not user.is_active
    user.save(update_fields=["is_active"])
    state = "activated" if user.is_active else "deactivated"
    messages.success(request, f"User {user.full_name} {state}.")
    return HttpResponseRedirect(reverse("accounts:user_list"))
