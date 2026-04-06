from django.contrib import admin

from .models import Alert, UserNotification, AlertSubscription


@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = [
        "strategy", "symbol", "signal_type", "entry_price",
        "confidence_score", "status", "result", "triggered_at",
    ]
    list_filter = ["status", "result", "signal_type", "symbol"]
    search_fields = ["strategy__name"]
    raw_id_fields = ["strategy"]


@admin.register(UserNotification)
class UserNotificationAdmin(admin.ModelAdmin):
    list_display = ["user", "title", "delivery_method", "is_read", "sent_at"]
    list_filter = ["delivery_method", "is_read"]
    search_fields = ["user__username", "title"]
    raw_id_fields = ["user", "alert"]


@admin.register(AlertSubscription)
class AlertSubscriptionAdmin(admin.ModelAdmin):
    list_display = [
        "user", "strategy", "notify_email",
        "notify_push", "notify_in_app", "created_at",
    ]
    raw_id_fields = ["user", "strategy"]
