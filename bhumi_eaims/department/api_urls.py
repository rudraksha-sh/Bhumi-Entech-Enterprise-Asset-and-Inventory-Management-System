from rest_framework import serializers, viewsets
from rest_framework.routers import DefaultRouter

from .models import Department


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = "__all__"
        read_only_fields = ("id", "created_at", "updated_at")


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    search_fields = ["name", "code"]
    filterset_fields = ["status", "is_active"]


router = DefaultRouter()
router.register("departments", DepartmentViewSet, basename="department")
urlpatterns = router.urls
