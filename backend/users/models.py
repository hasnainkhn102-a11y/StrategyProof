from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    PLAN_CHOICES = [
        ("free", "Free"),
        ("pro", "Pro"),
        ("premium", "Premium"),
    ]
    TRADING_STYLE_CHOICES = [
        ("scalper", "Scalper"),
        ("day_trader", "Day Trader"),
        ("swing", "Swing Trader"),
    ]
    SESSION_CHOICES = [
        ("asian", "Asian"),
        ("london", "London"),
        ("new_york", "New York"),
        ("multiple", "Multiple"),
    ]
    RISK_CHOICES = [
        ("conservative", "Conservative"),
        ("moderate", "Moderate"),
        ("aggressive", "Aggressive"),
    ]
    EXPERIENCE_CHOICES = [
        ("beginner", "Beginner (0-1 year)"),
        ("intermediate", "Intermediate (1-3 years)"),
        ("advanced", "Advanced (3+ years)"),
    ]

    plan = models.CharField(max_length=10, choices=PLAN_CHOICES, default="free")
    trading_style = models.CharField(
        max_length=20, choices=TRADING_STYLE_CHOICES, blank=True
    )
    preferred_session = models.CharField(
        max_length=20, choices=SESSION_CHOICES, blank=True
    )
    risk_tolerance = models.CharField(max_length=20, choices=RISK_CHOICES, blank=True)
    experience_level = models.CharField(
        max_length=20, choices=EXPERIENCE_CHOICES, blank=True
    )
    preferred_markets = models.JSONField(default=list, blank=True)
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
    bio = models.TextField(blank=True)
    has_completed_onboarding = models.BooleanField(default=False)
    favorite_strategies = models.ManyToManyField(
        "strategies.Strategy", blank=True, related_name="favorited_by"
    )

    class Meta:
        db_table = "users"
        verbose_name = "User"
        verbose_name_plural = "Users"

    def __str__(self):
        return self.username

    @property
    def is_pro(self):
        return self.plan in ("pro", "premium")

    @property
    def is_premium(self):
        return self.plan == "premium"
