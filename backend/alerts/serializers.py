from rest_framework import serializers

from .models import Alert, UserNotification, AlertSubscription


class AlertSerializer(serializers.ModelSerializer):
    strategy_name = serializers.CharField(source="strategy.name", read_only=True)
    trader_name = serializers.CharField(
        source="strategy.trader.name", read_only=True
    )

    class Meta:
        model = Alert
        fields = [
            "id", "strategy", "strategy_name", "trader_name",
            "symbol", "timeframe", "signal_type",
            "entry_price", "stop_loss", "take_profit",
            "confidence_score", "status", "result",
            "exit_price", "pnl", "chart_data",
            "triggered_at", "expires_at", "resolved_at",
        ]


class UserNotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserNotification
        fields = [
            "id", "alert", "title", "message",
            "delivery_method", "is_read", "link_url",
            "sent_at", "read_at",
        ]
        read_only_fields = ["id", "sent_at"]


class AlertSubscriptionSerializer(serializers.ModelSerializer):
    strategy_name = serializers.CharField(source="strategy.name", read_only=True)

    class Meta:
        model = AlertSubscription
        fields = [
            "id", "strategy", "strategy_name",
            "notify_email", "notify_push", "notify_in_app",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]
