from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from .serializers import (
    RegisterSerializer,
    UserProfileSerializer,
    OnboardingSerializer,
    ForgotPasswordSerializer,
    ResetPasswordSerializer,
)

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = [permissions.AllowAny]
    serializer_class = RegisterSerializer


class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class OnboardingView(generics.UpdateAPIView):
    serializer_class = OnboardingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def forgot_password(request):
    """Generate a password reset token and return it (in production, email it)."""
    serializer = ForgotPasswordSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    email = serializer.validated_data["email"]
    user = User.objects.get(email=email)

    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)

    reset_url = f"{request.META.get('HTTP_ORIGIN', 'http://localhost:3000')}/reset-password?uid={uid}&token={token}"

    # TODO: In production, send this URL via email (SendGrid / Resend)
    # For now, return it in the response for development
    return Response({
        "message": "Password reset instructions sent to your email.",
        "debug_reset_url": reset_url,
    })


@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def reset_password(request):
    """Reset password using the token from the email link."""
    serializer = ResetPasswordSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    token_data = serializer.validated_data["token"]
    try:
        parts = token_data.split(":")
        uid = parts[0]
        token = parts[1]
        user_id = force_str(urlsafe_base64_decode(uid))
        user = User.objects.get(pk=user_id)
    except (ValueError, IndexError, User.DoesNotExist):
        return Response(
            {"error": "Invalid or expired reset link."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if not default_token_generator.check_token(user, token):
        return Response(
            {"error": "Invalid or expired reset link."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user.set_password(serializer.validated_data["password"])
    user.save()

    return Response({"message": "Password reset successfully."})


@api_view(["GET"])
@permission_classes([permissions.AllowAny])
def strategy_match(request):
    """Match a user profile to the best strategies based on their preferences."""
    from backend.strategies.models import Strategy
    from backend.backtesting.models import BacktestResult
    from backend.strategies.serializers import StrategyListSerializer

    trading_style = request.query_params.get("trading_style", "")
    preferred_session = request.query_params.get("preferred_session", "")
    risk_tolerance = request.query_params.get("risk_tolerance", "")
    experience_level = request.query_params.get("experience_level", "")
    screen_time = request.query_params.get("screen_time", "")
    priority = request.query_params.get("priority", "")

    strategies = Strategy.objects.filter(status="active").select_related("trader")
    results = []

    for strategy in strategies:
        score = 0

        style_map = {
            "scalper": "scalping",
            "day_trader": "day_trade",
            "swing": "swing",
        }
        if style_map.get(trading_style) == strategy.style:
            score += 30

        session_map = {
            "london": "london",
            "new_york": "new_york",
            "asian": "asian",
            "multiple": "all",
        }
        if session_map.get(preferred_session) == strategy.session:
            score += 25
        elif strategy.session == "all":
            score += 15

        bt = BacktestResult.objects.filter(
            strategy=strategy, is_latest=True
        ).first()

        if bt:
            if priority == "win_rate" and float(bt.win_rate) >= 65:
                score += 20
            elif priority == "rr_ratio" and float(bt.avg_rr_ratio) >= 2.0:
                score += 20
            elif priority == "drawdown" and float(bt.max_drawdown) <= 10:
                score += 20

            if risk_tolerance == "conservative" and float(bt.max_drawdown) <= 8:
                score += 15
            elif risk_tolerance == "moderate" and float(bt.max_drawdown) <= 15:
                score += 15
            elif risk_tolerance == "aggressive":
                score += 10

            if float(bt.win_rate) >= 60:
                score += 10

        if experience_level == "beginner" and strategy.is_mechanical:
            score += 10
        elif experience_level == "advanced" and not strategy.is_mechanical:
            score += 5

        if screen_time == "short" and strategy.style == "swing":
            score += 10
        elif screen_time == "medium" and strategy.style == "day_trade":
            score += 10
        elif screen_time == "full" and strategy.style == "scalping":
            score += 10

        results.append({
            "strategy": StrategyListSerializer(strategy).data,
            "match_score": min(score, 100),
            "reasons": _get_match_reasons(strategy, bt, trading_style, preferred_session),
        })

    results.sort(key=lambda x: x["match_score"], reverse=True)
    return Response(results[:5])


def _get_match_reasons(strategy, bt, trading_style, preferred_session):
    reasons = []
    style_map = {"scalper": "scalping", "day_trader": "day_trade", "swing": "swing"}
    if style_map.get(trading_style) == strategy.style:
        reasons.append(f"Matches your {trading_style.replace('_', ' ')} style")
    session_labels = {"london": "London", "new_york": "New York", "asian": "Asian"}
    if strategy.session == preferred_session or strategy.session == "all":
        label = session_labels.get(preferred_session, preferred_session)
        reasons.append(f"Works in your preferred {label} session")
    if bt:
        if float(bt.win_rate) >= 65:
            reasons.append(f"{bt.win_rate}% win rate — above average")
        if float(bt.max_drawdown) <= 10:
            reasons.append(f"Low drawdown of {bt.max_drawdown}%")
    if strategy.is_mechanical:
        reasons.append("Fully mechanical — easy to follow")
    return reasons


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def toggle_favorite(request, strategy_id):
    """Add or remove a strategy from user's favorites."""
    from backend.strategies.models import Strategy

    try:
        strategy = Strategy.objects.get(id=strategy_id)
    except Strategy.DoesNotExist:
        return Response(
            {"error": "Strategy not found"}, status=status.HTTP_404_NOT_FOUND
        )

    user = request.user
    if user.favorite_strategies.filter(id=strategy_id).exists():
        user.favorite_strategies.remove(strategy)
        return Response({"status": "removed", "is_favorited": False})
    else:
        user.favorite_strategies.add(strategy)
        return Response({"status": "added", "is_favorited": True})


@api_view(["GET"])
@permission_classes([permissions.IsAuthenticated])
def my_favorites(request):
    """Get user's favorite strategies."""
    from backend.strategies.serializers import StrategyListSerializer

    strategies = request.user.favorite_strategies.all()
    serializer = StrategyListSerializer(strategies, many=True)
    return Response(serializer.data)
