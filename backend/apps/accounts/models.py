import uuid
from datetime import timedelta

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone

from apps.common.models import TimeStampedModel


class UserManager(BaseUserManager):
    """Custom manager for email-based User model."""

    def create_user(self, email: str, password: str | None = None, **extra_fields):
        if not email:
            raise ValueError("Users must have an email address.")
        email = self.normalize_email(email).lower()
        user = self.model(email=email, **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_superuser(self, email: str, password: str, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("is_verified", True)
        extra_fields.setdefault("primary_role", "SUPER_ADMIN")
        if not extra_fields.get("is_staff"):
            raise ValueError("Superuser must have is_staff=True.")
        if not extra_fields.get("is_superuser"):
            raise ValueError("Superuser must have is_superuser=True.")
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin, TimeStampedModel):
    """Enterprise SmartParking user account."""

    ROLE_CHOICES = [
        ("SUPER_ADMIN", "Super Admin"),
        ("PARKING_ADMIN", "Parking Administrator"),
        ("PARKING_OPERATOR", "Parking Operator / Attendant"),
        ("CUSTOMER", "Customer / Driver"),
        ("SECURITY_OFFICER", "Security / Gate Officer"),
        ("FINANCE_MANAGER", "Finance Manager"),
    ]

    email = models.EmailField(unique=True, max_length=255, db_index=True)
    full_name = models.CharField(max_length=150)
    phone_number = models.CharField(max_length=30, blank=True, default="")
    primary_role = models.CharField(max_length=32, choices=ROLE_CHOICES, default="CUSTOMER", db_index=True)
    is_active = models.BooleanField(default=True, db_index=True)
    is_staff = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=False)
    email_verified_at = models.DateTimeField(null=True, blank=True)
    avatar_url = models.URLField(blank=True, default="")
    preferred_language = models.CharField(max_length=16, default="en")
    timezone_name = models.CharField(max_length=64, default="UTC")
    failed_login_attempts = models.PositiveIntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    class Meta:
        db_table = "sp_users"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["email", "is_active"]),
            models.Index(fields=["primary_role", "is_active"]),
        ]

    def __str__(self) -> str:
        return f"{self.email} ({self.primary_role})"

    @property
    def is_locked(self) -> bool:
        return bool(self.locked_until and self.locked_until > timezone.now())

    def record_failed_login(self) -> None:
        self.failed_login_attempts += 1
        if self.failed_login_attempts >= 5:
            self.locked_until = timezone.now() + timedelta(minutes=15)
        self.save(update_fields=["failed_login_attempts", "locked_until", "updated_at"])

    def reset_failed_logins(self) -> None:
        if self.failed_login_attempts > 0 or self.locked_until is not None:
            self.failed_login_attempts = 0
            self.locked_until = None
            self.save(update_fields=["failed_login_attempts", "locked_until", "updated_at"])


class EmailVerificationToken(TimeStampedModel):
    """One-time email verification token."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="verification_tokens")
    token = models.UUIDField(default=uuid.uuid4, unique=True, db_index=True)
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "sp_email_verification_tokens"

    @property
    def is_valid(self) -> bool:
        return self.used_at is None and self.expires_at > timezone.now()


class PasswordResetToken(TimeStampedModel):
    """One-time password reset token."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="password_reset_tokens")
    token = models.UUIDField(default=uuid.uuid4, unique=True, db_index=True)
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "sp_password_reset_tokens"

    @property
    def is_valid(self) -> bool:
        return self.used_at is None and self.expires_at > timezone.now()


class LoginHistory(TimeStampedModel):
    """Security audit trail of user authentication attempts."""

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="login_history")
    email_attempted = models.EmailField(max_length=255, db_index=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True, default="")
    success = models.BooleanField(default=False, db_index=True)
    failure_reason = models.CharField(max_length=255, blank=True, default="")

    class Meta:
        db_table = "sp_login_history"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["email_attempted", "created_at"]),
            models.Index(fields=["success", "created_at"]),
        ]
