from apps.notifications.models import Notification


def send_notification(
    *,
    user,
    title: str,
    message: str,
    category: str = "BOOKING",
    channel: str = "IN_APP",
) -> Notification:
    """Create an in-app notification (and dispatch email/SMS hooks)."""
    return Notification.objects.create(
        user=user,
        title=title,
        message=message,
        category=category,
        channel=channel,
    )
