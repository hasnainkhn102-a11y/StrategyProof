from django.db import models


class Alert(models.Model):
    SIGNAL_CHOICES = [
        ("buy", "Buy"),
        ("sell", "Sell"),
    ]
    STATUS_CHOICES = [
        ("active", "Active"),
        ("expired", "Expired"),
        ("triggered", "Triggered"),
        ("cancelled", "Cancelled"),
    ]
    RESULT_CHOICES = [
        ("pending", "Pending"),
        ("win", "Win"),
        ("loss", "Loss"),
        ("breakeven", "Breakeven"),
    ]

    strategy = models.ForeignKey(
        "strategies.Strategy", on_delete=models.CASCADE, related_name="alerts"
    )
    symbol = models.CharField(max_length=20, default="XAUUSD")
    timeframe = models.CharField(max_length=10)
    signal_type = models.CharField(max_length=4, choices=SIGNAL_CHOICES)
    entry_price = models.DecimalField(max_digits=12, decimal_places=5)
    stop_loss = models.DecimalField(max_digits=12, decimal_places=5)
    take_profit = models.DecimalField(max_digits=12, decimal_places=5)
    confidence_score = models.PositiveIntegerField(
        default=0, help_text="Confidence percentage (0-100)"
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="active")
    result = models.CharField(max_length=10, choices=RESULT_CHOICES, default="pending")
    exit_price = models.DecimalField(
        max_digits=12, decimal_places=5, null=True, blank=True
    )
    pnl = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    chart_data = models.JSONField(default=dict, blank=True)
    triggered_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "alerts"
        ordering = ["-triggered_at"]

    def __str__(self):
        return (
            f"{self.strategy.name} — {self.signal_type.upper()} @ "
            f"{self.entry_price} ({self.status})"
        )


class UserNotification(models.Model):
    DELIVERY_CHOICES = [
        ("email", "Email"),
        ("push", "Push Notification"),
        ("in_app", "In-App"),
    ]

    user = models.ForeignKey(
        "users.User", on_delete=models.CASCADE, related_name="notifications"
    )
    alert = models.ForeignKey(
        Alert,
        on_delete=models.CASCADE,
        related_name="notifications",
        null=True,
        blank=True,
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    delivery_method = models.CharField(max_length=10, choices=DELIVERY_CHOICES)
    is_read = models.BooleanField(default=False)
    link_url = models.CharField(max_length=500, blank=True)
    sent_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "user_notifications"
        ordering = ["-sent_at"]

    def __str__(self):
        return f"{self.user.username}: {self.title}"


class AlertSubscription(models.Model):
    """Tracks which strategies a user wants alerts for."""

    user = models.ForeignKey(
        "users.User", on_delete=models.CASCADE, related_name="alert_subscriptions"
    )
    strategy = models.ForeignKey(
        "strategies.Strategy",
        on_delete=models.CASCADE,
        related_name="alert_subscribers",
    )
    notify_email = models.BooleanField(default=True)
    notify_push = models.BooleanField(default=True)
    notify_in_app = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "alert_subscriptions"
        unique_together = ["user", "strategy"]

    def __str__(self):
        return f"{self.user.username} → {self.strategy.name}"
