import json
from urllib.request import Request, urlopen
from .base import Notification


class WebhookNotification(Notification):
    """
    Generic Webhook notification using Python standard library.
    """
    
    def __init__(self, data: dict):
        self.data = data
        if "webhook_url" not in data:
            raise ValueError("webhook_url is required for Webhook")
    
    def format(self, message: dict) -> dict:
        """
        Format payload for Slack Incoming Webhook using Block Kit.
        """

        status = message.get("status", "N/A")
        risk = message.get("risk_overview", "Low").capitalize()
        details = message.get("summary", "No details provided")

        return {
            "blocks": [
                {
                    "type": "header",
                    "text": {
                        "type": "plain_text",
                        "text": "🚨 SSH Brute-Force Alert",
                        "emoji": True
                    }
                },
                {
                    "type": "section",
                    "fields": [
                        {
                            "type": "mrkdwn",
                            "text": f"*Status:*\n{status}"
                        },
                        {
                            "type": "mrkdwn",
                            "text": f"*Risk Level:*\n{risk}"
                        }
                    ]
                },
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"📌 *Details:*\n{details}"
                    }
                },
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": (
                            "⚠️ *Recommendations:*\n"
                            "• Investigate offending IP address(es)\n"
                            "• Review SSH hardening (fail2ban, key-only auth)\n"
                            "• Rotate credentials if needed"
                        )
                    }
                },
                {
                    "type": "divider"
                }
            ]
        }

        

    def _send(self, payload: dict) -> None:
        """
        Send JSON payload to webhook URL using HTTP POST.
        """
        api_url = self.data["webhook_url"]
        data = json.dumps(self.format(payload)).encode("utf-8")

        req = Request(
            api_url,
            data= data,
            headers={
                "Content-Type": "application/json",
                "User-Agent": "NotificationProvider/1.0",
            }
        )

        with urlopen(req, timeout=10) as resp:
            resp.read()
