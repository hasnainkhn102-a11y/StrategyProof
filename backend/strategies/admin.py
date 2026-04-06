from django.contrib import admin

from .models import (
    Trader,
    Strategy,
    StrategyRule,
    StrategyVote,
    StrategyComparison,
    StrategyComment,
    StrategyRequest,
)


class StrategyRuleInline(admin.TabularInline):
    model = StrategyRule
    extra = 1
    ordering = ["step_number"]


@admin.register(Trader)
class TraderAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "subscriber_count", "is_featured", "created_at"]
    list_filter = ["is_featured"]
    search_fields = ["name"]
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Strategy)
class StrategyAdmin(admin.ModelAdmin):
    list_display = [
        "name", "trader", "market", "style", "session",
        "status", "is_mechanical", "is_featured", "created_at",
    ]
    list_filter = ["market", "style", "session", "status", "is_mechanical", "is_featured"]
    search_fields = ["name", "trader__name", "description"]
    prepopulated_fields = {"slug": ("name",)}
    inlines = [StrategyRuleInline]
    raw_id_fields = ["trader"]


@admin.register(StrategyRule)
class StrategyRuleAdmin(admin.ModelAdmin):
    list_display = ["strategy", "step_number", "rule_type", "description", "is_required"]
    list_filter = ["rule_type", "is_required"]
    raw_id_fields = ["strategy"]


@admin.register(StrategyVote)
class StrategyVoteAdmin(admin.ModelAdmin):
    list_display = ["user", "strategy", "vote_type", "voted_at"]
    list_filter = ["vote_type"]
    raw_id_fields = ["user", "strategy"]


@admin.register(StrategyComparison)
class StrategyComparisonAdmin(admin.ModelAdmin):
    list_display = ["strategy_a", "strategy_b", "total_votes_a", "total_votes_b", "created_at"]
    raw_id_fields = ["strategy_a", "strategy_b"]


@admin.register(StrategyComment)
class StrategyCommentAdmin(admin.ModelAdmin):
    list_display = ["user", "strategy", "content_preview", "upvotes", "is_approved", "created_at"]
    list_filter = ["is_approved"]
    actions = ["approve_comments", "reject_comments"]
    raw_id_fields = ["user", "strategy", "parent"]

    @admin.display(description="Content")
    def content_preview(self, obj):
        return obj.content[:80]

    @admin.action(description="Approve selected comments")
    def approve_comments(self, request, queryset):
        queryset.update(is_approved=True)

    @admin.action(description="Reject selected comments")
    def reject_comments(self, request, queryset):
        queryset.update(is_approved=False)


@admin.register(StrategyRequest)
class StrategyRequestAdmin(admin.ModelAdmin):
    list_display = ["trader_name", "user", "upvotes", "status", "created_at"]
    list_filter = ["status"]
    search_fields = ["trader_name", "strategy_description"]
    raw_id_fields = ["user", "completed_strategy"]
