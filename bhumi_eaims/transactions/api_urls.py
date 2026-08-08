from rest_framework import serializers, viewsets
from rest_framework.routers import DefaultRouter

from .models import StockTransaction


class StockTransactionSerializer(serializers.ModelSerializer):
    item_code = serializers.CharField(source="item.item_code", read_only=True)
    txn_type_display = serializers.CharField(
        source="get_txn_type_display", read_only=True)
    user_name = serializers.CharField(source="user.full_name", read_only=True)

    class Meta:
        model = StockTransaction
        fields = "__all__"


class StockTransactionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = StockTransaction.objects.select_related(
        "item", "user", "department")
    serializer_class = StockTransactionSerializer
    filterset_fields = ["txn_type", "item", "department"]
    search_fields = ["item__name", "item__item_code", "reference"]


router = DefaultRouter()
router.register("transactions", StockTransactionViewSet, basename="txn")
urlpatterns = router.urls
