from django.contrib import admin

from .models import BacktestResult, Trade


class TradeInline(admin.TabularInline):
    model = Trade
    extra = 0
    fields = [
        "direction", "entry_price", "exit_price",
        "result", "pnl", "rr_ratio", "session",
    ]
    readonly_fields = ["pnl", "rr_ratio"]


@admin.register(BacktestResult)
class BacktestResultAdmin(admin.ModelAdmin):
    list_display = [
        "strategy", "period_start", "period_end",
        "total_trades", "win_rate", "profit_factor",
        "total_pnl", "max_drawdown", "is_latest", "tested_at",
    ]
    list_filter = ["is_latest", "strategy__market"]
    search_fields = ["strategy__name", "strategy__trader__name"]
    inlines = [TradeInline]
    raw_id_fields = ["strategy"]


@admin.register(Trade)
class TradeAdmin(admin.ModelAdmin):
    list_display = [
        "strategy", "direction", "entry_price", "exit_price",
        "result", "pnl", "rr_ratio", "session", "entry_time",
    ]
    list_filter = ["result", "direction", "session"]
    search_fields = ["strategy__name"]
    raw_id_fields = ["backtest", "strategy"]
