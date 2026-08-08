from rest_framework import serializers, viewsets
from rest_framework.routers import DefaultRouter

from .models import Supplier


class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = "__all__"
        read_only_fields = ("id", "created_at", "updated_at")


class SupplierViewSet(viewsets.ModelViewSet):
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer
    search_fields = ["name", "contact_person", "gst_number", "email"]


router = DefaultRouter()
router.register("suppliers", SupplierViewSet, basename="supplier")
urlpatterns = router.urls
