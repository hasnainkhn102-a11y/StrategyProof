from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend

from .models import MarketData, PaperTrade
from .serializers import MarketDataSerializer, PaperTradeSerializer, PaperTradeCloseSerializer


class MarketDataListView(generics.ListAPIView):
    serializer_class = MarketDataSerializer
    permission_classes = [permissions.AllowAny]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["symbol", "timeframe"]

    def get_queryset(self):
        return MarketData.objects.all()[:500]


# ── Paper Trading ────────────────────────────

class PaperTradeListCreateView(generics.ListCreateAPIView):
    serializer_class = PaperTradeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return PaperTrade.objects.filter(
            user=self.request.user
        ).select_related("strategy")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class PaperTradeDetailView(generics.RetrieveAPIView):
    serializer_class = PaperTradeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return PaperTrade.objects.filter(user=self.request.user)


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def close_paper_trade(request, pk):
    """Close a paper trade with the exit price."""
    try:
        trade = PaperTrade.objects.get(pk=pk, user=request.user, result="open")
    except PaperTrade.DoesNotExist:
        return Response(
            {"error": "Open trade not found"}, status=status.HTTP_404_NOT_FOUND
        )

    serializer = PaperTradeCloseSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    exit_price = serializer.validated_data["exit_price"]
    trade.exit_price = exit_price
    trade.closed_at = timezone.now()

    entry = float(trade.entry_price)
    sl = float(trade.stop_loss)
    tp = float(trade.take_profit)
    exit_p = float(exit_price)

    risk = abs(entry - sl)
    if risk == 0:
        trade.rr_ratio = 0
    else:
        if trade.direction == "long":
            trade.pnl = exit_p - entry
            trade.rr_ratio = round((exit_p - entry) / risk, 2)
        else:
            trade.pnl = entry - exit_p
            trade.rr_ratio = round((entry - exit_p) / risk, 2)

    if float(trade.pnl) > 0:
        trade.result = "win"
    elif float(trade.pnl) < 0:
        trade.result = "loss"
    else:
        trade.result = "breakeven"

    trade.save()
    return Response(PaperTradeSerializer(trade).data)


@api_view(["GET"])
@permission_classes([permissions.IsAuthenticated])
def paper_trade_stats(request):
    """Get user's paper trading statistics."""
    trades = PaperTrade.objects.filter(user=request.user).exclude(result="open")
    total = trades.count()

    if total == 0:
        return Response({
            "total_trades": 0,
            "wins": 0,
            "losses": 0,
            "win_rate": 0,
            "total_pnl": 0,
            "best_strategy": None,
        })

    wins = trades.filter(result="win").count()
    losses = trades.filter(result="loss").count()
    total_pnl = sum(float(t.pnl) for t in trades)

    from django.db.models import Count

    best = (
        trades.filter(result="win")
        .values("strategy__name")
        .annotate(count=Count("id"))
        .order_by("-count")
        .first()
    )

    return Response({
        "total_trades": total,
        "wins": wins,
        "losses": losses,
        "win_rate": round((wins / total) * 100, 1) if total else 0,
        "total_pnl": round(total_pnl, 2),
        "best_strategy": best["strategy__name"] if best else None,
    })
