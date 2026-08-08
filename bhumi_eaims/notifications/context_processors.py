from .models import Notification


def unread_notifications(request):
    if not request.user.is_authenticated:
        return {"unread_notifications_count": 0, "recent_notifications": []}
    qs = Notification.objects.filter(recipient=request.user)
    unread = qs.filter(read=False).count()
    return {
        "unread_notifications_count": unread,
        "recent_notifications": qs.order_by("-created_at")[:6],
    }
