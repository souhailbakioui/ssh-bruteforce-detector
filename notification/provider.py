from notification.webhook import WebhookNotification
from notification.telegram import TelegramNotification
from notification.smtp import SMTPNotification
class NotificationProvider:
    NOTIFICATION_MAP = {
        "telegram": TelegramNotification,
        "webhook": WebhookNotification,
        "smtp": SMTPNotification,
    }

    def send(self, type_: str, data: dict, summary: str = None) -> None:
        NotificationClass = self.NOTIFICATION_MAP.get(type_)
        if not NotificationClass:
            raise ValueError(f"Notification type '{type_}' is not supported")

        try:
            notification = NotificationClass(data)
            notification._send(summary)
            print(f"Info: Notification of type '{type_}' sent successfully")
        except Exception as e:
            self.handle_error(type_, e)

    def handle_error(self, type_: str, error: Exception) -> None:
        print(f"[Notification Error] type={type_} error={error}")

