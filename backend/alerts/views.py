from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend

from .models import Alert, UserNotification, AlertSubscription
from .serializers import (
    AlertSerializer,
    UserNotificationSerializer,
    AlertSubscriptionSerializer,
)


class AlertListView(generics.ListAPIView):
    serializer_class = AlertSerializer
    permission_classes = [permissions.AllowAny]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["strategy__slug", "status", "signal_type", "symbol"]

    def get_queryset(self):
        return Alert.objects.select_related(
            "strategy", "strategy__trader"
        ).order_by("-triggered_at")


class AlertDetailView(generics.RetrieveAPIView):
    queryset = Alert.objects.select_related("strategy", "strategy__trader")
    serializer_class = AlertSerializer
    permission_classes = [permissions.AllowAny]


class ActiveAlertsView(generics.ListAPIView):
    """Return currently active alerts across all strategies."""
    serializer_class = AlertSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Alert.objects.filter(
            status="active"
        ).select_related("strategy", "strategy__trader")


# ── Notifications ────────────────────────────

class NotificationListView(generics.ListAPIView):
    serializer_class = UserNotificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return UserNotification.objects.filter(user=self.request.user)


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def mark_notification_read(request, pk):
    from django.utils import timezone

    try:
        notification = UserNotification.objects.get(pk=pk, user=request.user)
    except UserNotification.DoesNotExist:
        return Response(
            {"error": "Notification not found"}, status=status.HTTP_404_NOT_FOUND
        )

    notification.is_read = True
    notification.read_at = timezone.now()
    notification.save()
    return Response({"status": "read"})


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def mark_all_read(request):
    from django.utils import timezone

    UserNotification.objects.filter(
        user=request.user, is_read=False
    ).update(is_read=True, read_at=timezone.now())
    return Response({"status": "all_read"})


# ── Alert Subscriptions ─────────────────────

class AlertSubscriptionListCreateView(generics.ListCreateAPIView):
    serializer_class = AlertSubscriptionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return AlertSubscription.objects.filter(
            user=self.request.user
        ).select_related("strategy")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class AlertSubscriptionDeleteView(generics.DestroyAPIView):
    serializer_class = AlertSubscriptionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return AlertSubscription.objects.filter(user=self.request.user)
