from django.contrib import admin

from .models import MarketData, PaperTrade


@admin.register(MarketData)
class MarketDataAdmin(admin.ModelAdmin):
    list_display = [
        "symbol", "timeframe", "timestamp",
        "open", "high", "low", "close", "volume",
    ]
    list_filter = ["symbol", "timeframe"]
    ordering = ["-timestamp"]


@admin.register(PaperTrade)
class PaperTradeAdmin(admin.ModelAdmin):
    list_display = [
        "user", "strategy", "direction", "entry_price",
        "exit_price", "result", "pnl", "opened_at",
    ]
    list_filter = ["result", "direction"]
    search_fields = ["user__username", "strategy__name"]
    raw_id_fields = ["user", "strategy", "alert"]
