from celery import Celery

from app.core.config import settings
from app.services.notification_service import NotificationService

celery_app = Celery(
    "notification_worker",
    broker=settings.redis_url,
    backend=settings.redis_url,
)
celery_app.conf.task_routes = {"app.workers.notification_worker.send_notification": {"queue": "notifications"}}


@celery_app.task(name="app.workers.notification_worker.send_notification")
def send_notification(event: str, payload: dict) -> dict[str, str]:
    notifier = NotificationService()
    if event == "ticket_created":
        notifier.send_ticket_created(payload["ticket_id"], payload["tenant_email"])
    elif event == "status_changed":
        notifier.send_status_changed(payload["ticket_id"], payload["status"])
    elif event == "ticket_closed":
        notifier.send_ticket_closed(payload["ticket_id"])
    elif event == "vendor_assigned":
        notifier.send_vendor_assigned(
            payload["ticket_id"],
            payload["vendor_name"],
            payload.get("vendor_email"),
            payload.get("tenant_email"),
        )
    return {"status": "sent"}
