from rest_framework import serializers

from .models import (
    Trader,
    Strategy,
    StrategyRule,
    StrategyVote,
    StrategyComparison,
    StrategyComment,
    StrategyRequest,
)


class TraderListSerializer(serializers.ModelSerializer):
    total_strategies = serializers.ReadOnlyField()
    avg_win_rate = serializers.ReadOnlyField()

    class Meta:
        model = Trader
        fields = [
            "id", "name", "slug", "profile_image", "bio",
            "youtube_channel_url", "subscriber_count",
            "total_strategies", "avg_win_rate", "is_featured",
        ]


class TraderDetailSerializer(serializers.ModelSerializer):
    total_strategies = serializers.ReadOnlyField()
    avg_win_rate = serializers.ReadOnlyField()
    strategies = serializers.SerializerMethodField()

    class Meta:
        model = Trader
        fields = [
            "id", "name", "slug", "profile_image", "bio",
            "youtube_channel_url", "subscriber_count",
            "total_strategies", "avg_win_rate", "is_featured",
            "strategies", "created_at",
        ]

    def get_strategies(self, obj):
        return StrategyListSerializer(
            obj.strategies.filter(status="active"), many=True
        ).data


class StrategyRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = StrategyRule
        fields = [
            "id", "step_number", "rule_type", "description",
            "indicator", "parameters", "is_required",
        ]


class StrategyListSerializer(serializers.ModelSerializer):
    trader_name = serializers.CharField(source="trader.name", read_only=True)
    trader_slug = serializers.CharField(source="trader.slug", read_only=True)
    trader_image = serializers.ImageField(source="trader.profile_image", read_only=True)
    win_rate = serializers.ReadOnlyField()
    total_saves = serializers.ReadOnlyField()

    class Meta:
        model = Strategy
        fields = [
            "id", "name", "slug", "description", "market",
            "timeframes", "style", "session", "status",
            "is_mechanical", "is_featured",
            "trader_name", "trader_slug", "trader_image",
            "win_rate", "total_saves", "created_at",
        ]


class StrategyDetailSerializer(serializers.ModelSerializer):
    trader = TraderListSerializer(read_only=True)
    rules = StrategyRuleSerializer(many=True, read_only=True)
    win_rate = serializers.ReadOnlyField()
    total_saves = serializers.ReadOnlyField()
    is_favorited = serializers.SerializerMethodField()
    latest_backtest = serializers.SerializerMethodField()

    class Meta:
        model = Strategy
        fields = [
            "id", "name", "slug", "description", "market",
            "timeframes", "style", "session", "video_source_url",
            "is_mechanical", "status", "is_featured",
            "trader", "rules", "win_rate", "total_saves",
            "is_favorited", "latest_backtest", "created_at",
        ]

    def get_is_favorited(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            return obj.favorited_by.filter(id=request.user.id).exists()
        return False

    def get_latest_backtest(self, obj):
        from backend.backtesting.serializers import BacktestResultSerializer

        bt = obj.latest_backtest
        return BacktestResultSerializer(bt).data if bt else None


class StrategyVoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = StrategyVote
        fields = ["id", "strategy", "vote_type", "voted_at"]
        read_only_fields = ["id", "voted_at"]


class StrategyComparisonSerializer(serializers.ModelSerializer):
    strategy_a_detail = StrategyListSerializer(source="strategy_a", read_only=True)
    strategy_b_detail = StrategyListSerializer(source="strategy_b", read_only=True)

    class Meta:
        model = StrategyComparison
        fields = [
            "id", "strategy_a", "strategy_b",
            "strategy_a_detail", "strategy_b_detail",
            "total_votes_a", "total_votes_b",
            "comparison_data", "created_at",
        ]


class StrategyCommentSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    replies = serializers.SerializerMethodField()

    class Meta:
        model = StrategyComment
        fields = [
            "id", "strategy", "user", "username", "parent",
            "content", "upvotes", "is_approved",
            "replies", "created_at",
        ]
        read_only_fields = ["id", "user", "upvotes", "is_approved", "created_at"]

    def get_replies(self, obj):
        if obj.replies.exists():
            return StrategyCommentSerializer(
                obj.replies.filter(is_approved=True), many=True
            ).data
        return []


class StrategyRequestSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = StrategyRequest
        fields = [
            "id", "user", "username", "trader_name",
            "strategy_description", "video_url", "upvotes",
            "status", "completed_strategy", "created_at",
        ]
        read_only_fields = [
            "id", "user", "upvotes", "status",
            "completed_strategy", "created_at",
        ]
