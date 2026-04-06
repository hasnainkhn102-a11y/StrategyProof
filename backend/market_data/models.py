from django.db import models


class MarketData(models.Model):
    TIMEFRAME_CHOICES = [
        ("1m", "1 Minute"),
        ("5m", "5 Minutes"),
        ("15m", "15 Minutes"),
        ("30m", "30 Minutes"),
        ("1h", "1 Hour"),
        ("4h", "4 Hours"),
        ("1d", "1 Day"),
        ("1w", "1 Week"),
    ]

    symbol = models.CharField(max_length=20, db_index=True)
    timeframe = models.CharField(max_length=5, choices=TIMEFRAME_CHOICES, db_index=True)
    timestamp = models.DateTimeField(db_index=True)
    open = models.DecimalField(max_digits=12, decimal_places=5)
    high = models.DecimalField(max_digits=12, decimal_places=5)
    low = models.DecimalField(max_digits=12, decimal_places=5)
    close = models.DecimalField(max_digits=12, decimal_places=5)
    volume = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    fetched_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "market_data"
        ordering = ["-timestamp"]
        unique_together = ["symbol", "timeframe", "timestamp"]
        indexes = [
            models.Index(fields=["symbol", "timeframe", "-timestamp"]),
        ]

    def __str__(self):
        return f"{self.symbol} {self.timeframe} — {self.timestamp}"


class PaperTrade(models.Model):
    DIRECTION_CHOICES = [
        ("long", "Long / Buy"),
        ("short", "Short / Sell"),
    ]
    RESULT_CHOICES = [
        ("open", "Open"),
        ("win", "Win"),
        ("loss", "Loss"),
        ("breakeven", "Breakeven"),
    ]

    user = models.ForeignKey(
        "users.User", on_delete=models.CASCADE, related_name="paper_trades"
    )
    strategy = models.ForeignKey(
        "strategies.Strategy", on_delete=models.CASCADE, related_name="paper_trades"
    )
    alert = models.ForeignKey(
        "alerts.Alert",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="paper_trades",
    )
    direction = models.CharField(max_length=5, choices=DIRECTION_CHOICES)
    entry_price = models.DecimalField(max_digits=12, decimal_places=5)
    stop_loss = models.DecimalField(max_digits=12, decimal_places=5)
    take_profit = models.DecimalField(max_digits=12, decimal_places=5)
    exit_price = models.DecimalField(
        max_digits=12, decimal_places=5, null=True, blank=True
    )
    lot_size = models.DecimalField(max_digits=6, decimal_places=2, default=0.01)
    risk_percent = models.DecimalField(max_digits=4, decimal_places=1, default=1.0)
    pnl = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    rr_ratio = models.DecimalField(
        max_digits=5, decimal_places=2, default=0, null=True, blank=True
    )
    result = models.CharField(max_length=10, choices=RESULT_CHOICES, default="open")
    opened_at = models.DateTimeField(auto_now_add=True)
    closed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "paper_trades"
        ordering = ["-opened_at"]

    def __str__(self):
        return (
            f"{self.user.username} — {self.strategy.name} — "
            f"{self.direction.upper()} ({self.result})"
        )

    @property
    def is_open(self):
        return self.result == "open"
