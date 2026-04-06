from django.db import models
from django.utils.text import slugify


class Trader(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    youtube_channel_url = models.URLField(blank=True)
    profile_image = models.ImageField(upload_to="traders/", blank=True, null=True)
    bio = models.TextField(blank=True)
    subscriber_count = models.CharField(max_length=50, blank=True)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "traders"
        ordering = ["name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    @property
    def total_strategies(self):
        return self.strategies.count()

    @property
    def avg_win_rate(self):
        from backend.backtesting.models import BacktestResult

        results = BacktestResult.objects.filter(strategy__trader=self)
        if not results.exists():
            return 0
        return round(
            results.aggregate(avg=models.Avg("win_rate"))["avg"] or 0, 1
        )


class Strategy(models.Model):
    MARKET_CHOICES = [
        ("XAUUSD", "Gold (XAUUSD)"),
        ("BTCUSD", "Bitcoin (BTCUSD)"),
        ("EURUSD", "EUR/USD"),
        ("GBPUSD", "GBP/USD"),
        ("US30", "Dow Jones (US30)"),
        ("NAS100", "Nasdaq (NAS100)"),
    ]
    STYLE_CHOICES = [
        ("scalping", "Scalping"),
        ("day_trade", "Day Trading"),
        ("swing", "Swing Trading"),
    ]
    SESSION_CHOICES = [
        ("asian", "Asian"),
        ("london", "London"),
        ("new_york", "New York"),
        ("all", "All Sessions"),
    ]
    STATUS_CHOICES = [
        ("active", "Active"),
        ("testing", "Testing"),
        ("retired", "Retired"),
    ]

    trader = models.ForeignKey(
        Trader, on_delete=models.CASCADE, related_name="strategies"
    )
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    description = models.TextField()
    market = models.CharField(max_length=20, choices=MARKET_CHOICES, default="XAUUSD")
    timeframes = models.JSONField(
        default=list, help_text='e.g. ["15m", "1h", "4h"]'
    )
    style = models.CharField(max_length=20, choices=STYLE_CHOICES, default="day_trade")
    session = models.CharField(
        max_length=20, choices=SESSION_CHOICES, default="all"
    )
    video_source_url = models.URLField(blank=True)
    is_mechanical = models.BooleanField(
        default=True,
        help_text="Can this strategy be fully automated with code?",
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="active")
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "strategies"
        ordering = ["-created_at"]
        verbose_name_plural = "Strategies"

    def __str__(self):
        return f"{self.name} — {self.trader.name}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(f"{self.trader.name}-{self.name}")
        super().save(*args, **kwargs)

    @property
    def latest_backtest(self):
        return self.backtest_results.order_by("-tested_at").first()

    @property
    def win_rate(self):
        bt = self.latest_backtest
        return bt.win_rate if bt else 0

    @property
    def total_saves(self):
        return self.favorited_by.count()


class StrategyRule(models.Model):
    RULE_TYPE_CHOICES = [
        ("entry", "Entry"),
        ("exit", "Exit"),
        ("stop_loss", "Stop Loss"),
        ("take_profit", "Take Profit"),
        ("filter", "Filter / Condition"),
    ]

    strategy = models.ForeignKey(
        Strategy, on_delete=models.CASCADE, related_name="rules"
    )
    step_number = models.PositiveIntegerField()
    rule_type = models.CharField(max_length=20, choices=RULE_TYPE_CHOICES)
    description = models.TextField()
    indicator = models.CharField(
        max_length=50, blank=True, help_text="e.g. EMA, RSI, MACD"
    )
    parameters = models.JSONField(
        default=dict,
        blank=True,
        help_text='e.g. {"period": 50, "source": "close"}',
    )
    is_required = models.BooleanField(default=True)

    class Meta:
        db_table = "strategy_rules"
        ordering = ["strategy", "step_number"]

    def __str__(self):
        return f"Step {self.step_number}: {self.description[:60]}"


class StrategyVote(models.Model):
    VOTE_CHOICES = [
        ("upvote", "Upvote"),
        ("downvote", "Downvote"),
    ]

    user = models.ForeignKey(
        "users.User", on_delete=models.CASCADE, related_name="strategy_votes"
    )
    strategy = models.ForeignKey(
        Strategy, on_delete=models.CASCADE, related_name="votes"
    )
    vote_type = models.CharField(max_length=10, choices=VOTE_CHOICES)
    voted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "strategy_votes"
        unique_together = ["user", "strategy"]

    def __str__(self):
        return f"{self.user.username} {self.vote_type}d {self.strategy.name}"


class StrategyComparison(models.Model):
    strategy_a = models.ForeignKey(
        Strategy, on_delete=models.CASCADE, related_name="comparisons_as_a"
    )
    strategy_b = models.ForeignKey(
        Strategy, on_delete=models.CASCADE, related_name="comparisons_as_b"
    )
    total_votes_a = models.PositiveIntegerField(default=0)
    total_votes_b = models.PositiveIntegerField(default=0)
    comparison_data = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "strategy_comparisons"
        unique_together = ["strategy_a", "strategy_b"]

    def __str__(self):
        return f"{self.strategy_a.name} vs {self.strategy_b.name}"


class StrategyComment(models.Model):
    strategy = models.ForeignKey(
        Strategy, on_delete=models.CASCADE, related_name="comments"
    )
    user = models.ForeignKey(
        "users.User", on_delete=models.CASCADE, related_name="strategy_comments"
    )
    parent = models.ForeignKey(
        "self", on_delete=models.CASCADE, null=True, blank=True, related_name="replies"
    )
    content = models.TextField()
    upvotes = models.PositiveIntegerField(default=0)
    is_approved = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "strategy_comments"
        ordering = ["-upvotes", "-created_at"]

    def __str__(self):
        return f"{self.user.username}: {self.content[:50]}"


class StrategyRequest(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("in_progress", "In Progress"),
        ("completed", "Completed"),
        ("rejected", "Rejected"),
    ]

    user = models.ForeignKey(
        "users.User", on_delete=models.CASCADE, related_name="strategy_requests"
    )
    trader_name = models.CharField(max_length=100)
    strategy_description = models.TextField()
    video_url = models.URLField(blank=True)
    upvotes = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    completed_strategy = models.ForeignKey(
        Strategy,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="source_request",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "strategy_requests"
        ordering = ["-upvotes", "-created_at"]

    def __str__(self):
        return f"Request: {self.trader_name} — {self.strategy_description[:50]}"
