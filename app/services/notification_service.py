from enum import Enum


class NotificationChannel(str, Enum):
    EMAIL = "email"
    SMS = "sms"


class NotificationService:
    def __init__(self) -> None:
        self.sender = "no-reply@property-management.local"

    def send_ticket_created(self, ticket_id: str, tenant_email: str) -> None:
        self._send_email(tenant_email, "Ticket Created", f"Your ticket {ticket_id} has been created.")

    def send_vendor_assigned(
        self,
        ticket_id: str,
        vendor_name: str,
        vendor_email: str | None = None,
        tenant_email: str | None = None,
    ) -> None:
        if vendor_email:
            self._send_email(
                vendor_email,
                "Ticket Assigned",
                f"Ticket {ticket_id} has been assigned to you, {vendor_name}.",
            )
        else:
            self._send_email(
                "vendor@service.local",
                "Ticket Assigned",
                f"Ticket {ticket_id} has been assigned to {vendor_name}.",
            )

        if tenant_email:
            self._send_email(
                tenant_email,
                "Vendor Assigned",
                f"Your ticket {ticket_id} has been assigned to vendor {vendor_name}.",
            )

    def send_status_changed(self, ticket_id: str, status: str) -> None:
        self._send_email("tenant@service.local", "Status Updated", f"Ticket {ticket_id} status changed to {status}.")

    def send_ticket_closed(self, ticket_id: str) -> None:
        self._send_email("tenant@service.local", "Ticket Closed", f"Ticket {ticket_id} has been closed.")

    def _send_email(self, to: str, subject: str, message: str) -> None:
        print(f"[Notification] {to} | {subject} | {message}")
