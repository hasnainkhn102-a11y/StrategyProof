from django.db.models import Avg, Count
from rest_framework import generics, permissions, status, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend

from .models import (
    Trader,
    Strategy,
    StrategyVote,
    StrategyComparison,
    StrategyComment,
    StrategyRequest,
)
from .serializers import (
    TraderListSerializer,
    TraderDetailSerializer,
    StrategyListSerializer,
    StrategyDetailSerializer,
    StrategyVoteSerializer,
    StrategyComparisonSerializer,
    StrategyCommentSerializer,
    StrategyRequestSerializer,
)


# ── Homepage Data ────────────────────────────

@api_view(["GET"])
@permission_classes([permissions.AllowAny])
def homepage_data(request):
    """Single endpoint returning all homepage data."""
    from backend.backtesting.models import BacktestResult
    from backend.alerts.models import Alert
    from backend.alerts.serializers import AlertSerializer

    # Leaderboard top 5
    leaderboard = []
    latest_backtests = BacktestResult.objects.filter(
        is_latest=True
    ).select_related("strategy", "strategy__trader").order_by("-win_rate")[:5]

    for rank, bt in enumerate(latest_backtests, 1):
        leaderboard.append({
            "rank": rank,
            "strategy_id": bt.strategy.id,
            "strategy_name": bt.strategy.name,
            "strategy_slug": bt.strategy.slug,
            "trader_name": bt.strategy.trader.name,
            "trader_slug": bt.strategy.trader.slug,
            "win_rate": float(bt.win_rate),
            "total_pnl": float(bt.total_pnl),
            "avg_rr_ratio": float(bt.avg_rr_ratio),
            "profit_factor": float(bt.profit_factor),
            "total_trades": bt.total_trades,
        })

    # Featured strategy
    featured = Strategy.objects.filter(
        is_featured=True, status="active"
    ).select_related("trader").first()
    featured_data = None
    if featured:
        ft_bt = BacktestResult.objects.filter(
            strategy=featured, is_latest=True
        ).first()
        featured_data = {
            "id": featured.id,
            "name": featured.name,
            "slug": featured.slug,
            "trader_name": featured.trader.name,
            "trader_slug": featured.trader.slug,
            "market": featured.market,
            "description": featured.description[:200],
            "win_rate": float(ft_bt.win_rate) if ft_bt else 0,
            "total_pnl": float(ft_bt.total_pnl) if ft_bt else 0,
            "total_trades": ft_bt.total_trades if ft_bt else 0,
        }

    # Latest alerts
    recent_alerts = Alert.objects.select_related(
        "strategy", "strategy__trader"
    ).order_by("-triggered_at")[:5]
    alerts_data = AlertSerializer(recent_alerts, many=True).data

    # Stats
    total_strategies = Strategy.objects.filter(status="active").count()
    total_traders = Trader.objects.count()
    from backend.backtesting.models import Trade
    total_trades = Trade.objects.count()

    return Response({
        "leaderboard": leaderboard,
        "featured_strategy": featured_data,
        "recent_alerts": alerts_data,
        "stats": {
            "total_strategies": total_strategies,
            "total_traders": total_traders,
            "total_backtested_trades": total_trades,
        },
    })


# ── Traders ──────────────────────────────────

class TraderListView(generics.ListAPIView):
    queryset = Trader.objects.all()
    serializer_class = TraderListSerializer
    permission_classes = [permissions.AllowAny]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["name"]
    ordering_fields = ["name", "created_at"]


class TraderDetailView(generics.RetrieveAPIView):
    queryset = Trader.objects.all()
    serializer_class = TraderDetailSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = "slug"


@api_view(["GET"])
@permission_classes([permissions.AllowAny])
def trader_guru_truth(request, slug):
    """Guru Truth report: aggregated performance data for a trader's strategies."""
    from backend.backtesting.models import BacktestResult

    try:
        trader = Trader.objects.get(slug=slug)
    except Trader.DoesNotExist:
        return Response({"error": "Trader not found"}, status=status.HTTP_404_NOT_FOUND)

    strategies = Strategy.objects.filter(trader=trader, status="active")
    strategy_reports = []

    total_trades_all = 0
    total_wins_all = 0
    total_pnl_all = 0

    for strategy in strategies:
        bt = BacktestResult.objects.filter(strategy=strategy, is_latest=True).first()
        if not bt:
            continue

        total_trades_all += bt.total_trades
        total_wins_all += bt.winning_trades
        total_pnl_all += float(bt.total_pnl)

        strategy_reports.append({
            "strategy_id": strategy.id,
            "strategy_name": strategy.name,
            "strategy_slug": strategy.slug,
            "market": strategy.market,
            "style": strategy.style,
            "session": strategy.session,
            "win_rate": float(bt.win_rate),
            "total_trades": bt.total_trades,
            "total_pnl": float(bt.total_pnl),
            "profit_factor": float(bt.profit_factor),
            "avg_rr_ratio": float(bt.avg_rr_ratio),
            "max_drawdown": float(bt.max_drawdown),
            "sharpe_ratio": float(bt.sharpe_ratio) if bt.sharpe_ratio else None,
            "session_breakdown": bt.session_breakdown,
        })

    overall_win_rate = round(total_wins_all / total_trades_all * 100, 1) if total_trades_all else 0
    best_strategy = max(strategy_reports, key=lambda x: x["win_rate"]) if strategy_reports else None
    worst_strategy = min(strategy_reports, key=lambda x: x["win_rate"]) if strategy_reports else None

    verdict = "unrated"
    if overall_win_rate >= 65:
        verdict = "proven"
    elif overall_win_rate >= 55:
        verdict = "mixed"
    else:
        verdict = "questionable"

    # Compute session analysis
    all_sessions = {}
    for sr in strategy_reports:
        if sr.get("session_breakdown"):
            for sess, data in sr["session_breakdown"].items():
                if sess not in all_sessions:
                    all_sessions[sess] = {"total_wr": 0, "count": 0}
                all_sessions[sess]["total_wr"] += data["win_rate"]
                all_sessions[sess]["count"] += 1
    session_avgs = {s: round(d["total_wr"] / d["count"], 1) for s, d in all_sessions.items() if d["count"]}
    best_session = max(session_avgs, key=session_avgs.get) if session_avgs else "unknown"
    worst_session = min(session_avgs, key=session_avgs.get) if session_avgs else "unknown"

    avg_rr = round(sum(s["avg_rr_ratio"] for s in strategy_reports) / len(strategy_reports), 1) if strategy_reports else 0
    avg_drawdown = round(sum(s["max_drawdown"] for s in strategy_reports) / len(strategy_reports), 1) if strategy_reports else 0

    # Generate "Claims vs Data" rows
    claims_vs_data = [
        {
            "claim": "High win rate (80%+)",
            "data": f"{overall_win_rate}%",
            "match": overall_win_rate >= 75,
        },
        {
            "claim": f"Easy 1:3 risk-reward",
            "data": f"Avg 1:{avg_rr}",
            "match": avg_rr >= 2.8,
        },
        {
            "claim": "Works in any session",
            "data": f"Best in {best_session.replace('_', ' ').title()} only",
            "match": session_avgs.get(worst_session, 0) >= 55 if session_avgs else False,
        },
        {
            "claim": "Low risk / small drawdowns",
            "data": f"Avg {avg_drawdown}% max drawdown",
            "match": avg_drawdown <= 10,
        },
    ]

    # Generate analysis paragraph
    name = trader.name
    analysis_parts = []

    if verdict == "proven":
        analysis_parts.append(
            f"{name}'s strategies hold up well under backtesting."
        )
    elif verdict == "mixed":
        analysis_parts.append(
            f"{name}'s strategies show mixed results in backtesting — some work, some don't."
        )
    else:
        analysis_parts.append(
            f"{name}'s strategies underperform their YouTube claims in rigorous backtesting."
        )

    if best_strategy and worst_strategy and best_strategy != worst_strategy:
        analysis_parts.append(
            f'The strongest strategy is "{best_strategy["strategy_name"]}" '
            f'with a {best_strategy["win_rate"]}% win rate, '
            f'while "{worst_strategy["strategy_name"]}" trails at {worst_strategy["win_rate"]}%.'
        )

    if best_session != worst_session and session_avgs:
        analysis_parts.append(
            f"Performance is best during the {best_session.replace('_', ' ').title()} session "
            f"({session_avgs[best_session]}%) and weakest during "
            f"{worst_session.replace('_', ' ').title()} ({session_avgs[worst_session]}%)."
        )

    if avg_rr < 2.5:
        analysis_parts.append(
            f"The average risk-reward ratio of 1:{avg_rr} is lower than the commonly advertised 1:3+."
        )

    if overall_win_rate >= 60:
        analysis_parts.append("Overall, a solid set of strategies worth studying.")
    else:
        analysis_parts.append("Use caution — results may not justify the hype.")

    analysis_text = " ".join(analysis_parts)

    return Response({
        "trader": {
            "id": trader.id,
            "name": trader.name,
            "slug": trader.slug,
            "bio": trader.bio,
            "youtube_channel_url": trader.youtube_channel_url,
            "subscriber_count": trader.subscriber_count,
        },
        "verdict": verdict,
        "overall_stats": {
            "total_strategies": len(strategy_reports),
            "total_trades": total_trades_all,
            "overall_win_rate": overall_win_rate,
            "total_pnl": round(total_pnl_all, 2),
        },
        "claims_vs_data": claims_vs_data,
        "analysis": analysis_text,
        "best_session": best_session.replace("_", " ").title(),
        "worst_session": worst_session.replace("_", " ").title(),
        "best_strategy": best_strategy,
        "worst_strategy": worst_strategy,
        "strategies": strategy_reports,
    })


# ── Strategies ───────────────────────────────

class StrategyListView(generics.ListAPIView):
    queryset = Strategy.objects.filter(status="active").select_related("trader")
    serializer_class = StrategyListSerializer
    permission_classes = [permissions.AllowAny]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["market", "style", "session", "trader__slug", "is_featured"]
    search_fields = ["name", "description", "trader__name"]
    ordering_fields = ["created_at", "name"]


class StrategyDetailView(generics.RetrieveAPIView):
    queryset = Strategy.objects.select_related("trader").prefetch_related("rules")
    serializer_class = StrategyDetailSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = "slug"


# ── Leaderboard ──────────────────────────────

@api_view(["GET"])
@permission_classes([permissions.AllowAny])
def strategy_leaderboard(request):
    """Return strategies ranked by win rate from their latest backtest."""
    from backend.backtesting.models import BacktestResult

    latest_backtests = BacktestResult.objects.filter(is_latest=True).select_related(
        "strategy", "strategy__trader"
    ).order_by("-win_rate")

    data = []
    for rank, bt in enumerate(latest_backtests, 1):
        data.append({
            "rank": rank,
            "strategy_id": bt.strategy.id,
            "strategy_name": bt.strategy.name,
            "strategy_slug": bt.strategy.slug,
            "trader_name": bt.strategy.trader.name,
            "trader_slug": bt.strategy.trader.slug,
            "win_rate": float(bt.win_rate),
            "total_pnl": float(bt.total_pnl),
            "avg_rr_ratio": float(bt.avg_rr_ratio),
            "profit_factor": float(bt.profit_factor),
            "total_trades": bt.total_trades,
            "max_drawdown": float(bt.max_drawdown),
        })

    return Response(data)


# ── Voting ───────────────────────────────────

@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def vote_strategy(request, strategy_id):
    """Upvote or downvote a strategy."""
    vote_type = request.data.get("vote_type", "upvote")
    try:
        strategy = Strategy.objects.get(id=strategy_id)
    except Strategy.DoesNotExist:
        return Response({"error": "Strategy not found"}, status=status.HTTP_404_NOT_FOUND)

    vote, created = StrategyVote.objects.update_or_create(
        user=request.user,
        strategy=strategy,
        defaults={"vote_type": vote_type},
    )
    return Response(StrategyVoteSerializer(vote).data)


# ── Comparisons ──────────────────────────────

class ComparisonListView(generics.ListAPIView):
    queryset = StrategyComparison.objects.select_related("strategy_a", "strategy_b")
    serializer_class = StrategyComparisonSerializer
    permission_classes = [permissions.AllowAny]


@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def compare_strategies(request):
    """Compare two strategies side by side."""
    strategy_a_id = request.data.get("strategy_a")
    strategy_b_id = request.data.get("strategy_b")

    if not strategy_a_id or not strategy_b_id:
        return Response(
            {"error": "Both strategy_a and strategy_b are required."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    from backend.backtesting.models import BacktestResult

    try:
        strat_a = Strategy.objects.select_related("trader").get(id=strategy_a_id)
        strat_b = Strategy.objects.select_related("trader").get(id=strategy_b_id)
    except Strategy.DoesNotExist:
        return Response(
            {"error": "One or both strategies not found."},
            status=status.HTTP_404_NOT_FOUND,
        )

    bt_a = BacktestResult.objects.filter(strategy=strat_a, is_latest=True).first()
    bt_b = BacktestResult.objects.filter(strategy=strat_b, is_latest=True).first()

    def backtest_data(bt):
        if not bt:
            return None
        return {
            "win_rate": float(bt.win_rate),
            "profit_factor": float(bt.profit_factor),
            "total_pnl": float(bt.total_pnl),
            "max_drawdown": float(bt.max_drawdown),
            "avg_rr_ratio": float(bt.avg_rr_ratio),
            "total_trades": bt.total_trades,
            "session_breakdown": bt.session_breakdown,
            "day_breakdown": bt.day_breakdown,
        }

    return Response({
        "strategy_a": StrategyListSerializer(strat_a).data,
        "strategy_b": StrategyListSerializer(strat_b).data,
        "backtest_a": backtest_data(bt_a),
        "backtest_b": backtest_data(bt_b),
    })


# ── Comments ─────────────────────────────────

class CommentListCreateView(generics.ListCreateAPIView):
    serializer_class = StrategyCommentSerializer

    def get_permissions(self):
        if self.request.method == "GET":
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        return StrategyComment.objects.filter(
            strategy__slug=self.kwargs["slug"],
            parent=None,
            is_approved=True,
        )

    def perform_create(self, serializer):
        strategy = Strategy.objects.get(slug=self.kwargs["slug"])
        serializer.save(user=self.request.user, strategy=strategy)


# ── Strategy Requests ────────────────────────

class StrategyRequestListCreateView(generics.ListCreateAPIView):
    queryset = StrategyRequest.objects.all()
    serializer_class = StrategyRequestSerializer

    def get_permissions(self):
        if self.request.method == "GET":
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def upvote_request(request, pk):
    """Upvote a strategy request."""
    try:
        strategy_request = StrategyRequest.objects.get(pk=pk)
    except StrategyRequest.DoesNotExist:
        return Response(
            {"error": "Request not found"}, status=status.HTTP_404_NOT_FOUND
        )

    strategy_request.upvotes += 1
    strategy_request.save()
    return Response({"upvotes": strategy_request.upvotes})
