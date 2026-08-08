from rest_framework import serializers, viewsets
from rest_framework.routers import DefaultRouter

from .models import Warehouse


class WarehouseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warehouse
        fields = "__all__"
        read_only_fields = ("id", "created_at", "updated_at")


class WarehouseViewSet(viewsets.ModelViewSet):
    queryset = Warehouse.objects.all()
    serializer_class = WarehouseSerializer
    search_fields = ["name", "location", "rack", "shelf", "bin_code"]
    filterset_fields = ["is_active"]


router = DefaultRouter()
router.register("warehouses", WarehouseViewSet, basename="warehouse")
urlpatterns = router.urls
