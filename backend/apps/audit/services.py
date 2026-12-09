from typing import Any

from apps.audit.models import AuditLog


def log_audit_event(
    *,
    actor=None,
    action: str,
    resource_type: str,
    resource_id: str = "",
    severity: str = "INFO",
    details: dict[str, Any] | None = None,
    request=None,
) -> AuditLog:
    """Create a structured audit log entry."""
    ip_address = None
    user_agent = ""
    if request is not None:
        forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
        ip_address = forwarded.split(",")[0].strip() if forwarded else request.META.get("REMOTE_ADDR")
        user_agent = request.META.get("HTTP_USER_AGENT", "")[:500]

    actor_obj = actor if (actor and getattr(actor, "is_authenticated", False)) else None
    actor_email = getattr(actor_obj, "email", "") if actor_obj else ""

    return AuditLog.objects.create(
        actor=actor_obj,
        actor_email=actor_email,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        severity=severity,
        ip_address=ip_address,
        user_agent=user_agent,
        details=details or {},
    )
