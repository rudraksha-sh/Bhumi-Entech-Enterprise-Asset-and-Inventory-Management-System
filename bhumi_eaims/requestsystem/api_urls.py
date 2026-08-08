from rest_framework import serializers, viewsets
from rest_framework.routers import DefaultRouter

from .models import InventoryRequest


class InventoryRequestSerializer(serializers.ModelSerializer):
    item_code = serializers.CharField(source="item.item_code", read_only=True)
    requester_name = serializers.CharField(source="requester.full_name", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = InventoryRequest
        fields = "__all__"
        read_only_fields = ("id", "created_at", "updated_at",
                            "requester", "reviewed_by", "reviewed_at",
                            "issue_date", "actual_return_date", "status")


class InventoryRequestViewSet(viewsets.ModelViewSet):
    queryset = InventoryRequest.objects.select_related(
        "item", "requester", "reviewed_by")
    serializer_class = InventoryRequestSerializer
    search_fields = ["item__name", "purpose"]
    filterset_fields = ["status", "priority", "requester", "item"]

    def perform_create(self, serializer):
        serializer.save(
            requester=self.request.user,
            created_by=self.request.user,
            updated_by=self.request.user,
        )


router = DefaultRouter()
router.register("requests", InventoryRequestViewSet, basename="request")
urlpatterns = router.urls
