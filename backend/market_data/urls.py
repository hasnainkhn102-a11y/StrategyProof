from django.urls import path

from . import views

app_name = "market_data"

urlpatterns = [
    # Market Data
    path("candles/", views.MarketDataListView.as_view(), name="candles"),
    # Paper Trading
    path("paper-trades/", views.PaperTradeListCreateView.as_view(), name="paper-trade-list"),
    path("paper-trades/stats/", views.paper_trade_stats, name="paper-trade-stats"),
    path(
        "paper-trades/<int:pk>/",
        views.PaperTradeDetailView.as_view(),
        name="paper-trade-detail",
    ),
    path(
        "paper-trades/<int:pk>/close/",
        views.close_paper_trade,
        name="paper-trade-close",
    ),
]
