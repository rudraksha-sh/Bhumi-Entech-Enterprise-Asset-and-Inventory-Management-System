"""Audit middleware - lightweight capture of mutating HTTP requests."""
from django.utils.deprecation import MiddlewareMixin

from common.utils import client_ip, user_agent

from .models import AuditLog


TRACKED_METHODS = {"POST", "PUT", "PATCH", "DELETE"}
SKIP_PREFIXES = ("/static/", "/media/", "/api/v1/auth/token")


class AuditMiddleware(MiddlewareMixin):
    """Persist a lightweight audit trail for mutating requests."""

    def process_response(self, request, response):
        try:
            if (
                request.method in TRACKED_METHODS
                and getattr(request, "user", None)
                and request.user.is_authenticated
                and not any(request.path.startswith(p) for p in SKIP_PREFIXES)
                and response.status_code < 500
            ):
                action = {
                    "POST": AuditLog.ACTION_CREATE,
                    "PUT": AuditLog.ACTION_UPDATE,
                    "PATCH": AuditLog.ACTION_UPDATE,
                    "DELETE": AuditLog.ACTION_DELETE,
                }.get(request.method, AuditLog.ACTION_VIEW)

                module = (request.path.strip("/").split("/") or ["root"])[0]
                AuditLog.objects.create(
                    user=request.user,
                    action=action,
                    module=module,
                    method=request.method,
                    path=request.path[:300],
                    ip_address=client_ip(request) or None,
                    user_agent=user_agent(request),
                    description=f"{request.method} {request.path}",
                )
        except Exception:  # never break the response pipeline for audit
            pass
        return response
