"""REST API views for authentication & user CRUD."""
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from common.choices import UserRole

from .models import User
from .serializers import UserSerializer


class IsSuperAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and (request.user.is_superuser or request.user.role == UserRole.SUPER_ADMIN)
        )


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all().select_related("department")
    serializer_class = UserSerializer
    permission_classes = [IsSuperAdmin]
    search_fields = ["username", "email", "employee_id", "first_name", "last_name"]
    filterset_fields = ["role", "is_active", "department"]

    @action(detail=False, methods=["get"], permission_classes=[permissions.IsAuthenticated])
    def me(self, request):
        return Response(UserSerializer(request.user).data)
