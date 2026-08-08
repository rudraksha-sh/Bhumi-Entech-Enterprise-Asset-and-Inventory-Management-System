"""Role-based access decorators & mixins."""
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied

from common.choices import UserRole


def role_required(*allowed_roles: str):
    """Restrict a Django view function to the listed roles."""

    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def _wrapped(request, *args, **kwargs):
            user = request.user
            if user.is_superuser or user.role in allowed_roles:
                return view_func(request, *args, **kwargs)
            raise PermissionDenied("Your role does not have access to this section.")
        return _wrapped

    return decorator


class RoleRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Class-based view helper - set ``allowed_roles`` tuple on the view."""

    allowed_roles: tuple[str, ...] = ()

    def test_func(self) -> bool:
        user = self.request.user
        if not user.is_authenticated:
            return False
        return user.is_superuser or user.role in self.allowed_roles


ADMIN_ONLY = (UserRole.SUPER_ADMIN,)
ADMIN_OR_MANAGER = (UserRole.SUPER_ADMIN, UserRole.STORE_MANAGER)
STAFF_ROLES = (UserRole.SUPER_ADMIN, UserRole.STORE_MANAGER, UserRole.ENGINEER)
ALL_ROLES = (
    UserRole.SUPER_ADMIN,
    UserRole.STORE_MANAGER,
    UserRole.ENGINEER,
    UserRole.MANAGEMENT,
)
