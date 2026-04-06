from django.urls import path

from . import views

app_name = "alerts"

urlpatterns = [
    # Alerts
    path("", views.AlertListView.as_view(), name="alert-list"),
    path("active/", views.ActiveAlertsView.as_view(), name="active-alerts"),
    path("<int:pk>/", views.AlertDetailView.as_view(), name="alert-detail"),
    # Notifications
    path("notifications/", views.NotificationListView.as_view(), name="notification-list"),
    path(
        "notifications/<int:pk>/read/",
        views.mark_notification_read,
        name="mark-read",
    ),
    path("notifications/read-all/", views.mark_all_read, name="mark-all-read"),
    # Alert Subscriptions
    path(
        "subscriptions/",
        views.AlertSubscriptionListCreateView.as_view(),
        name="subscription-list",
    ),
    path(
        "subscriptions/<int:pk>/",
        views.AlertSubscriptionDeleteView.as_view(),
        name="subscription-delete",
    ),
]
