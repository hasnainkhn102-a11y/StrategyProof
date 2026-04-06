from rest_framework import generics, permissions
from django_filters.rest_framework import DjangoFilterBackend

from .models import BacktestResult, Trade
from .serializers import BacktestResultSerializer, BacktestDetailSerializer, TradeSerializer


class BacktestResultListView(generics.ListAPIView):
    queryset = BacktestResult.objects.select_related("strategy", "strategy__trader")
    serializer_class = BacktestResultSerializer
    permission_classes = [permissions.AllowAny]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["strategy__slug", "is_latest"]


class BacktestResultDetailView(generics.RetrieveAPIView):
    queryset = BacktestResult.objects.select_related(
        "strategy", "strategy__trader"
    ).prefetch_related("trades")
    serializer_class = BacktestDetailSerializer
    permission_classes = [permissions.AllowAny]


class TradeListView(generics.ListAPIView):
    serializer_class = TradeSerializer
    permission_classes = [permissions.AllowAny]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["result", "direction", "session"]

    def get_queryset(self):
        return Trade.objects.filter(
            backtest_id=self.kwargs["backtest_id"]
        ).select_related("strategy")
