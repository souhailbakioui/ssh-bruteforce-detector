import smtplib
from email.message import EmailMessage
from .base import Notification


class SMTPNotification(Notification):
    """
    Generic SMTP Email notification using Python standard library.
    """

    def __init__(self, data: dict):
        """
        Expected keys in data:
        - smtp_server (str)
        - smtp_port (int)
        - smtp_user (str, optional)
        - smtp_password (str, optional)
        - from_email (str)
        - to_email (str) or list of emails
        - use_tls (bool, default True)
        """
        self.data = data
        required_keys = ["smtp_server", "smtp_port", "from_email", "to_email"]
        for key in required_keys:
            if key not in data:
                raise ValueError(f"{key} is required for SMTPNotification")

    def format(self, message: dict) -> EmailMessage:
        """
        Format the email message.
        Returns an `EmailMessage` object ready to send.
        """
        status = message.get("status", "N/A")
        risk = message.get("risk_overview", "Low").capitalize()
        details = message.get("summary", "No details provided")

        subject = f"🚨 SSH Brute-Force Alert — {status}"
        body = (
            f"SSH Brute-Force Alert\n\n"
            f"Status: {status}\n"
            f"Risk Level: {risk}\n\n"
            f"Details:\n{details}\n\n"
            f"Recommendations:\n"
            "• Investigate offending IP address(es)\n"
            "• Review SSH hardening (fail2ban, key-only auth)\n"
            "• Rotate credentials if needed"
        )

        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = self.data["from_email"]
        if isinstance(self.data["to_email"], list):
            msg["To"] = ", ".join(self.data["to_email"])
        else:
            msg["To"] = self.data["to_email"]
        msg.set_content(body)
        return msg

    def _send(self, message: dict) -> None:
        """
        Send the email via SMTP.
        """
        msg = self.format(message)

        server_address = self.data["smtp_server"]
        server_port = self.data["smtp_port"]
        use_tls = self.data.get("use_tls", True)
        smtp_user = self.data.get("smtp_user")
        smtp_password = self.data.get("smtp_password")

        with smtplib.SMTP(server_address, server_port, timeout=10) as server:
            if use_tls:
                server.starttls()
            if smtp_user and smtp_password:
                server.login(smtp_user, smtp_password)
            server.send_message(msg)
