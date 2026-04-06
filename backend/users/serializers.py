from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = [
            "id", "username", "email", "password", "password_confirm",
        ]

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError(
                {"password_confirm": "Passwords do not match."}
            )
        return attrs

    def create(self, validated_data):
        validated_data.pop("password_confirm")
        user = User.objects.create_user(**validated_data)
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    total_paper_trades = serializers.SerializerMethodField()
    total_favorites = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id", "username", "email", "avatar", "bio", "plan",
            "trading_style", "preferred_session", "risk_tolerance",
            "experience_level", "preferred_markets",
            "has_completed_onboarding", "total_paper_trades",
            "total_favorites", "date_joined",
        ]
        read_only_fields = ["id", "email", "plan", "date_joined"]

    def get_total_paper_trades(self, obj):
        return obj.paper_trades.count()

    def get_total_favorites(self, obj):
        return obj.favorite_strategies.count()


class ForgotPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        if not User.objects.filter(email=value).exists():
            raise serializers.ValidationError("No account found with this email.")
        return value


class ResetPasswordSerializer(serializers.Serializer):
    token = serializers.CharField()
    password = serializers.CharField(validators=[validate_password])
    password_confirm = serializers.CharField()

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError(
                {"password_confirm": "Passwords do not match."}
            )
        return attrs


class OnboardingSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "trading_style", "preferred_session", "risk_tolerance",
            "experience_level", "preferred_markets",
        ]

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.has_completed_onboarding = True
        instance.save()
        return instance
