from rest_framework import serializers

from .models import MarketData, PaperTrade


class MarketDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = MarketData
        fields = [
            "id", "symbol", "timeframe", "timestamp",
            "open", "high", "low", "close", "volume",
        ]


class PaperTradeSerializer(serializers.ModelSerializer):
    strategy_name = serializers.CharField(source="strategy.name", read_only=True)
    is_open = serializers.ReadOnlyField()

    class Meta:
        model = PaperTrade
        fields = [
            "id", "strategy", "strategy_name", "alert",
            "direction", "entry_price", "stop_loss", "take_profit",
            "exit_price", "lot_size", "risk_percent",
            "pnl", "rr_ratio", "result", "is_open",
            "opened_at", "closed_at",
        ]
        read_only_fields = ["id", "pnl", "rr_ratio", "result", "opened_at", "closed_at"]


class PaperTradeCloseSerializer(serializers.Serializer):
    exit_price = serializers.DecimalField(max_digits=12, decimal_places=5)
