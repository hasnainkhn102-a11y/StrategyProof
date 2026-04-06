from django.urls import path

from . import views

app_name = "strategies"

urlpatterns = [
    # Homepage
    path("homepage/", views.homepage_data, name="homepage-data"),
    # Traders
    path("traders/", views.TraderListView.as_view(), name="trader-list"),
    path("traders/<slug:slug>/", views.TraderDetailView.as_view(), name="trader-detail"),
    path("traders/<slug:slug>/guru-truth/", views.trader_guru_truth, name="trader-guru-truth"),
    # Strategies
    path("", views.StrategyListView.as_view(), name="strategy-list"),
    path("<slug:slug>/", views.StrategyDetailView.as_view(), name="strategy-detail"),
    # Leaderboard
    path("leaderboard/data/", views.strategy_leaderboard, name="leaderboard"),
    # Voting
    path("<int:strategy_id>/vote/", views.vote_strategy, name="vote-strategy"),
    # Comparisons
    path("compare/list/", views.ComparisonListView.as_view(), name="comparison-list"),
    path("compare/run/", views.compare_strategies, name="compare-strategies"),
    # Comments
    path(
        "<slug:slug>/comments/",
        views.CommentListCreateView.as_view(),
        name="strategy-comments",
    ),
    # Strategy Requests
    path(
        "requests/list/",
        views.StrategyRequestListCreateView.as_view(),
        name="request-list",
    ),
    path(
        "requests/<int:pk>/upvote/",
        views.upvote_request,
        name="upvote-request",
    ),
]
