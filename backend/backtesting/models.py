from django.db import models


class BacktestResult(models.Model):
    strategy = models.ForeignKey(
        "strategies.Strategy",
        on_delete=models.CASCADE,
        related_name="backtest_results",
    )
    period_start = models.DateField()
    period_end = models.DateField()
    total_trades = models.PositiveIntegerField(default=0)
    winning_trades = models.PositiveIntegerField(default=0)
    losing_trades = models.PositiveIntegerField(default=0)
    breakeven_trades = models.PositiveIntegerField(default=0)
    win_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    profit_factor = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    total_pnl = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    max_drawdown = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    avg_rr_ratio = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    sharpe_ratio = models.DecimalField(
        max_digits=6, decimal_places=2, default=0, null=True, blank=True
    )
    best_month = models.CharField(max_length=20, blank=True)
    worst_month = models.CharField(max_length=20, blank=True)
    monthly_breakdown = models.JSONField(
        default=list,
        blank=True,
        help_text="Monthly stats: [{month, trades, wins, losses, win_rate, pnl}]",
    )
    session_breakdown = models.JSONField(
        default=dict,
        blank=True,
        help_text='Session stats: {"london": {win_rate, trades}, ...}',
    )
    day_breakdown = models.JSONField(
        default=dict,
        blank=True,
        help_text='Day stats: {"monday": {win_rate, trades}, ...}',
    )
    equity_curve_data = models.JSONField(
        default=list,
        blank=True,
        help_text="Equity curve points: [{date, balance}]",
    )
    tested_at = models.DateTimeField(auto_now_add=True)
    is_latest = models.BooleanField(
        default=True, help_text="Is this the most recent backtest for this strategy?"
    )

    class Meta:
        db_table = "backtest_results"
        ordering = ["-tested_at"]

    def __str__(self):
        return (
            f"{self.strategy.name} — {self.period_start} to {self.period_end} "
            f"({self.win_rate}%)"
        )

    def save(self, *args, **kwargs):
        if self.is_latest:
            BacktestResult.objects.filter(
                strategy=self.strategy, is_latest=True
            ).exclude(pk=self.pk).update(is_latest=False)
        super().save(*args, **kwargs)


class Trade(models.Model):
    DIRECTION_CHOICES = [
        ("long", "Long / Buy"),
        ("short", "Short / Sell"),
    ]
    RESULT_CHOICES = [
        ("win", "Win"),
        ("loss", "Loss"),
        ("breakeven", "Breakeven"),
    ]
    SESSION_CHOICES = [
        ("asian", "Asian"),
        ("london", "London"),
        ("new_york", "New York"),
    ]

    backtest = models.ForeignKey(
        BacktestResult, on_delete=models.CASCADE, related_name="trades"
    )
    strategy = models.ForeignKey(
        "strategies.Strategy", on_delete=models.CASCADE, related_name="backtest_trades"
    )
    direction = models.CharField(max_length=5, choices=DIRECTION_CHOICES)
    entry_price = models.DecimalField(max_digits=12, decimal_places=5)
    stop_loss = models.DecimalField(max_digits=12, decimal_places=5)
    take_profit = models.DecimalField(max_digits=12, decimal_places=5)
    exit_price = models.DecimalField(max_digits=12, decimal_places=5)
    pnl = models.DecimalField(max_digits=10, decimal_places=2)
    rr_ratio = models.DecimalField(max_digits=5, decimal_places=2)
    result = models.CharField(max_length=10, choices=RESULT_CHOICES)
    entry_time = models.DateTimeField()
    exit_time = models.DateTimeField()
    session = models.CharField(max_length=10, choices=SESSION_CHOICES, blank=True)
    day_of_week = models.CharField(max_length=10, blank=True)
    chart_screenshot = models.ImageField(
        upload_to="trade_screenshots/", blank=True, null=True
    )
    notes = models.TextField(blank=True)

    class Meta:
        db_table = "trades"
        ordering = ["-entry_time"]

    def __str__(self):
        return (
            f"{self.strategy.name} — {self.direction.upper()} — "
            f"{self.result.upper()} ({self.rr_ratio}R)"
        )
