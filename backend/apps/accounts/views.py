from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import generics, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView

from apps.accounts.models import EmailVerificationToken, LoginHistory, PasswordResetToken
from apps.accounts.serializers import (
    AdminUserManageSerializer,
    LoginHistorySerializer,
    LoginSerializer,
    PasswordChangeSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    RegisterSerializer,
    UserSerializer,
)
from apps.audit.services import log_audit_event
from apps.rbac.permissions import HasPermission

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    """Public customer registration endpoint."""

    permission_classes = [permissions.AllowAny]
    serializer_class = RegisterSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        token_obj = EmailVerificationToken.objects.create(
            user=user,
            expires_at=timezone.now() + timedelta(hours=24),
        )
        refresh = RefreshToken.for_user(user)
        log_audit_event(
            actor=user,
            action="USER_REGISTERED",
            resource_type="User",
            resource_id=str(user.id),
            details={"email": user.email, "role": user.primary_role},
            request=request,
        )
        return Response(
            {
                "user": UserSerializer(user).data,
                "tokens": {
                    "access": str(refresh.access_token),
                    "refresh": str(refresh),
                },
                "verification_token": str(token_obj.token),
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    """JWT login endpoint with brute-force lockout and login history."""

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        refresh = RefreshToken.for_user(user)
        log_audit_event(
            actor=user,
            action="USER_LOGIN",
            resource_type="User",
            resource_id=str(user.id),
            details={"email": user.email},
            request=request,
        )
        return Response(
            {
                "user": UserSerializer(user).data,
                "tokens": {
                    "access": str(refresh.access_token),
                    "refresh": str(refresh),
                },
            },
            status=status.HTTP_200_OK,
        )


class LogoutView(APIView):
    """Blacklist the refresh token on logout."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except Exception:
                return Response(
                    {"detail": "Invalid or expired refresh token."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        log_audit_event(
            actor=request.user,
            action="USER_LOGOUT",
            resource_type="User",
            resource_id=str(request.user.id),
            request=request,
        )
        return Response({"detail": "Successfully logged out."}, status=status.HTTP_200_OK)


class CustomTokenRefreshView(TokenRefreshView):
    """JWT refresh endpoint."""

    permission_classes = [permissions.AllowAny]


class ProfileView(generics.RetrieveUpdateAPIView):
    """Retrieve or update the authenticated user's profile."""

    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user


class PasswordChangeView(APIView):
    """Change password for authenticated user."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = PasswordChangeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = request.user
        if not user.check_password(serializer.validated_data["current_password"]):
            return Response(
                {"current_password": ["Current password is incorrect."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user.set_password(serializer.validated_data["new_password"])
        user.save(update_fields=["password", "updated_at"])
        log_audit_event(
            actor=user,
            action="PASSWORD_CHANGED",
            resource_type="User",
            resource_id=str(user.id),
            request=request,
        )
        return Response({"detail": "Password updated successfully."})


class VerifyEmailView(APIView):
    """Verify user email via one-time token."""

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        token_value = request.data.get("token")
        if not token_value:
            return Response({"detail": "Token is required."}, status=status.HTTP_400_BAD_REQUEST)
        token_obj = EmailVerificationToken.objects.filter(token=token_value).select_related("user").first()
        if not token_obj or not token_obj.is_valid:
            return Response({"detail": "Invalid or expired verification token."}, status=status.HTTP_400_BAD_REQUEST)
        token_obj.used_at = timezone.now()
        token_obj.save(update_fields=["used_at"])
        user = token_obj.user
        user.is_verified = True
        user.email_verified_at = timezone.now()
        user.save(update_fields=["is_verified", "email_verified_at", "updated_at"])
        return Response({"detail": "Email verified successfully."})


class PasswordResetRequestView(APIView):
    """Initiate password reset flow."""

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = User.objects.filter(email=serializer.validated_data["email"].lower()).first()
        response_data = {"detail": "If an account exists, a password reset token has been generated."}
        if user:
            token_obj = PasswordResetToken.objects.create(
                user=user,
                expires_at=timezone.now() + timedelta(hours=2),
            )
            response_data["reset_token"] = str(token_obj.token)
        return Response(response_data, status=status.HTTP_200_OK)


class PasswordResetConfirmView(APIView):
    """Complete password reset with token."""

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        token_obj = (
            PasswordResetToken.objects.filter(token=serializer.validated_data["token"]).select_related("user").first()
        )
        if not token_obj or not token_obj.is_valid:
            return Response({"detail": "Invalid or expired reset token."}, status=status.HTTP_400_BAD_REQUEST)
        user = token_obj.user
        user.set_password(serializer.validated_data["new_password"])
        user.reset_failed_logins()
        user.save(update_fields=["password", "updated_at"])
        token_obj.used_at = timezone.now()
        token_obj.save(update_fields=["used_at"])
        return Response({"detail": "Password has been reset successfully."})


class UserManagementViewSet(viewsets.ModelViewSet):
    """Admin user management endpoints protected by RBAC permissions."""

    queryset = User.objects.all().order_by("-created_at")
    serializer_class = AdminUserManageSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission]
    required_permission_map = {
        "list": "users.view",
        "retrieve": "users.view",
        "create": "users.manage",
        "update": "users.manage",
        "partial_update": "users.manage",
        "destroy": "users.manage",
        "activate": "users.manage",
        "deactivate": "users.manage",
        "login_history": "audit.view",
    }
    filterset_fields = ["primary_role", "is_active", "is_verified"]
    search_fields = ["email", "full_name", "phone_number"]

    def perform_create(self, serializer):
        user = serializer.save()
        log_audit_event(
            actor=self.request.user,
            action="ADMIN_USER_CREATED",
            resource_type="User",
            resource_id=str(user.id),
            details={"email": user.email, "role": user.primary_role},
            request=self.request,
        )

    def perform_update(self, serializer):
        user = serializer.save()
        log_audit_event(
            actor=self.request.user,
            action="ADMIN_USER_UPDATED",
            resource_type="User",
            resource_id=str(user.id),
            details={"email": user.email, "role": user.primary_role, "is_active": user.is_active},
            request=self.request,
        )

    @action(detail=True, methods=["post"])
    def activate(self, request, pk=None):
        user = self.get_object()
        user.is_active = True
        user.reset_failed_logins()
        user.save(update_fields=["is_active", "updated_at"])
        log_audit_event(
            actor=request.user,
            action="USER_ACTIVATED",
            resource_type="User",
            resource_id=str(user.id),
            request=request,
        )
        return Response(UserSerializer(user).data)

    @action(detail=True, methods=["post"])
    def deactivate(self, request, pk=None):
        user = self.get_object()
        if user == request.user:
            return Response(
                {"detail": "You cannot deactivate your own account."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user.is_active = False
        user.save(update_fields=["is_active", "updated_at"])
        log_audit_event(
            actor=request.user,
            action="USER_DEACTIVATED",
            resource_type="User",
            resource_id=str(user.id),
            request=request,
        )
        return Response(UserSerializer(user).data)

    @action(detail=True, methods=["get"], url_path="login-history")
    def login_history(self, request, pk=None):
        user = self.get_object()
        history = LoginHistory.objects.filter(user=user)[:50]
        return Response(LoginHistorySerializer(history, many=True).data)
