from rest_framework import serializers, viewsets
from rest_framework.routers import DefaultRouter

from .models import Item, ItemDocument, ItemImage


class ItemImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ItemImage
        fields = ["id", "image", "caption", "is_primary", "created_at"]


class ItemDocumentSerializer(serializers.ModelSerializer):
    kind_display = serializers.CharField(source="get_kind_display", read_only=True)

    class Meta:
        model = ItemDocument
        fields = ["id", "kind", "kind_display", "title", "file", "notes", "created_at"]


class ItemSerializer(serializers.ModelSerializer):
    images = ItemImageSerializer(many=True, read_only=True)
    documents = ItemDocumentSerializer(many=True, read_only=True)
    stock_health = serializers.CharField(read_only=True)
    available_stock = serializers.IntegerField(read_only=True)
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = Item
        fields = "__all__"
        read_only_fields = ("id", "created_at", "updated_at",
                            "qr_image", "barcode_image")


class ItemViewSet(viewsets.ModelViewSet):
    queryset = Item.objects.select_related(
        "category", "subcategory", "supplier", "warehouse",
    ).prefetch_related("images", "documents")
    serializer_class = ItemSerializer
    search_fields = ["name", "item_code", "serial_number",
                     "part_number", "barcode_value", "brand"]
    filterset_fields = ["category", "subcategory", "supplier",
                        "warehouse", "status", "is_active"]


router = DefaultRouter()
router.register("items", ItemViewSet, basename="item")
urlpatterns = router.urls
