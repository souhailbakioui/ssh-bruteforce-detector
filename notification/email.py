import smtplib
from email.message import EmailMessage
import ssl
from .base import Notifier

class EmailNotifier(Notifier):
    def __init__(self, smtp_host: str, smtp_port: int | None = None, smtp_user: str | None = None, smtp_pass: str | None = None, use_tls: bool = False, use_starttls: bool = False, sender: str | None = None, recipients: list[str] | None = None):
        self.smtp_host = smtp_host
        self.smtp_port = smtp_port or (465 if use_tls else 25)
        self.smtp_user = smtp_user
        self.smtp_pass = smtp_pass
        self.use_tls = use_tls
        self.use_starttls = use_starttls
        self.sender = sender or smtp_user
        self.recipients = recipients or []

    def send(self, message: str) -> None:
        subject = "SSH Brute-force Alert"
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = self.sender
        msg["To"] = ", ".join(self.recipients)
        msg.set_content(message)
        if self.use_tls:
            context = ssl.create_default_context()
            with smtplib.SMTP_SSL(self.smtp_host, self.smtp_port, context=context) as server:
                if self.smtp_user and self.smtp_pass:
                    server.login(self.smtp_user, self.smtp_pass)
                server.send_message(msg)
        else:
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                if self.use_starttls:
                    context = ssl.create_default_context()
                    server.starttls(context=context)
                if self.smtp_user and self.smtp_pass:
                    server.login(self.smtp_user, self.smtp_pass)
                server.send_message(msg)
