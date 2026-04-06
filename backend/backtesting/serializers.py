from rest_framework import serializers

from .models import BacktestResult, Trade


class TradeSerializer(serializers.ModelSerializer):
    strategy_name = serializers.CharField(source="strategy.name", read_only=True)

    class Meta:
        model = Trade
        fields = [
            "id", "strategy", "strategy_name", "direction",
            "entry_price", "stop_loss", "take_profit", "exit_price",
            "pnl", "rr_ratio", "result", "entry_time", "exit_time",
            "session", "day_of_week", "chart_screenshot", "notes",
        ]


class BacktestResultSerializer(serializers.ModelSerializer):
    strategy_name = serializers.CharField(source="strategy.name", read_only=True)
    trader_name = serializers.CharField(source="strategy.trader.name", read_only=True)

    class Meta:
        model = BacktestResult
        fields = [
            "id", "strategy", "strategy_name", "trader_name",
            "period_start", "period_end",
            "total_trades", "winning_trades", "losing_trades",
            "breakeven_trades", "win_rate", "profit_factor",
            "total_pnl", "max_drawdown", "avg_rr_ratio",
            "sharpe_ratio", "best_month", "worst_month",
            "monthly_breakdown", "session_breakdown",
            "day_breakdown", "equity_curve_data",
            "is_latest", "tested_at",
        ]


class BacktestDetailSerializer(BacktestResultSerializer):
    trades = TradeSerializer(many=True, read_only=True)

    class Meta(BacktestResultSerializer.Meta):
        fields = BacktestResultSerializer.Meta.fields + ["trades"]
