from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from apps.accounts.models import LoginHistory, User


class UserSerializer(serializers.ModelSerializer):
    """Public/profile representation of a User."""

    roles = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "full_name",
            "phone_number",
            "primary_role",
            "roles",
            "permissions",
            "is_active",
            "is_verified",
            "email_verified_at",
            "avatar_url",
            "preferred_language",
            "timezone_name",
            "last_login",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "email",
            "primary_role",
            "is_active",
            "is_verified",
            "email_verified_at",
            "last_login",
            "created_at",
        ]

    def get_roles(self, obj: User) -> list[str]:
        from apps.rbac.services import get_user_role_codes

        return get_user_role_codes(obj)

    def get_permissions(self, obj: User) -> list[str]:
        from apps.rbac.services import get_user_permission_codes

        return sorted(get_user_permission_codes(obj))


class RegisterSerializer(serializers.ModelSerializer):
    """Customer registration serializer."""

    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ["email", "full_name", "phone_number", "password", "password_confirm"]

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError({"password_confirm": "Passwords do not match."})
        validate_password(attrs["password"])
        return attrs

    def create(self, validated_data):
        validated_data.pop("password_confirm")
        password = validated_data.pop("password")
        user = User.objects.create_user(
            password=password,
            primary_role="CUSTOMER",
            **validated_data,
        )
        from apps.rbac.services import assign_role_to_user

        assign_role_to_user(user, "CUSTOMER")
        return user


class LoginSerializer(serializers.Serializer):
    """Email + password login serializer."""

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs["email"].lower().strip()
        password = attrs["password"]
        request = self.context.get("request")
        ip_address = request.META.get("REMOTE_ADDR") if request else None
        user_agent = request.META.get("HTTP_USER_AGENT", "") if request else ""

        existing = User.objects.filter(email=email).first()
        if existing and existing.is_locked:
            LoginHistory.objects.create(
                user=existing,
                email_attempted=email,
                ip_address=ip_address,
                user_agent=user_agent,
                success=False,
                failure_reason="Account temporarily locked due to failed attempts",
            )
            raise serializers.ValidationError("Account is temporarily locked due to too many failed login attempts.")

        user = authenticate(request=request, email=email, password=password)
        if not user:
            if existing:
                existing.record_failed_login()
            LoginHistory.objects.create(
                user=existing,
                email_attempted=email,
                ip_address=ip_address,
                user_agent=user_agent,
                success=False,
                failure_reason="Invalid credentials",
            )
            raise serializers.ValidationError("Invalid email or password.")

        if not user.is_active:
            LoginHistory.objects.create(
                user=user,
                email_attempted=email,
                ip_address=ip_address,
                user_agent=user_agent,
                success=False,
                failure_reason="Account deactivated",
            )
            raise serializers.ValidationError("This account has been deactivated.")

        user.reset_failed_logins()
        user.last_login_ip = ip_address
        user.save(update_fields=["last_login_ip"])
        LoginHistory.objects.create(
            user=user,
            email_attempted=email,
            ip_address=ip_address,
            user_agent=user_agent,
            success=True,
        )
        attrs["user"] = user
        return attrs


class AdminUserManageSerializer(serializers.ModelSerializer):
    """Serializer used by Super Admin to create or update users and roles."""

    password = serializers.CharField(write_only=True, required=False, min_length=8)

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "full_name",
            "phone_number",
            "primary_role",
            "is_active",
            "is_verified",
            "password",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def create(self, validated_data):
        password = validated_data.pop("password", None)
        role_code = validated_data.get("primary_role", "CUSTOMER")
        user = User.objects.create_user(password=password, **validated_data)
        from apps.rbac.services import assign_role_to_user

        assign_role_to_user(user, role_code)
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        new_role = validated_data.get("primary_role")
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        if new_role:
            from apps.rbac.services import sync_primary_role

            sync_primary_role(instance, new_role)
        return instance


class PasswordChangeSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)

    def validate_new_password(self, value):
        validate_password(value)
        return value


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    token = serializers.UUIDField()
    new_password = serializers.CharField(write_only=True, min_length=8)

    def validate_new_password(self, value):
        validate_password(value)
        return value


class LoginHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = LoginHistory
        fields = ["id", "email_attempted", "ip_address", "user_agent", "success", "failure_reason", "created_at"]
