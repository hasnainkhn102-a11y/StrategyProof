from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from . import views

app_name = "users"

urlpatterns = [
    # Auth
    path("register/", views.RegisterView.as_view(), name="register"),
    path("login/", TokenObtainPairView.as_view(), name="login"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("forgot-password/", views.forgot_password, name="forgot-password"),
    path("reset-password/", views.reset_password, name="reset-password"),
    # Profile
    path("profile/", views.ProfileView.as_view(), name="profile"),
    path("onboarding/", views.OnboardingView.as_view(), name="onboarding"),
    # Strategy Match
    path("strategy-match/", views.strategy_match, name="strategy-match"),
    # Favorites
    path("favorites/", views.my_favorites, name="favorites"),
    path(
        "favorites/<int:strategy_id>/toggle/",
        views.toggle_favorite,
        name="toggle-favorite",
    ),
]
