from django.urls import path

from . import views

app_name = "backtesting"

urlpatterns = [
    path("", views.BacktestResultListView.as_view(), name="backtest-list"),
    path("<int:pk>/", views.BacktestResultDetailView.as_view(), name="backtest-detail"),
    path(
        "<int:backtest_id>/trades/",
        views.TradeListView.as_view(),
        name="trade-list",
    ),
]
