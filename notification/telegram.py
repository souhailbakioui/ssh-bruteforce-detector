from .base import Notification
from urllib.parse import urlencode
from urllib.request import Request, urlopen


class TelegramNotification(Notification):
    def __init__(self, data: dict):
        self.data = data
        if "bot_token" not in data:
            raise ValueError("bot_token is required for Telegram")

        if "chat_id" not in data:
            raise ValueError("chat_id is required for Telegram")

    def format(self, message: dict) -> dict:
        """
        Format message for Telegram with emojis and Markdown.
        Expects message to be a dict with keys:
        - status
        - risk_overview
        - summary
        """

        text = (
            f"🚨 *SSH Brute-Force Alert*\n\n"
            f"*Status:* {message.get('status', 'N/A')}\n"
            f"*Risk Level:* {message.get('risk_overview', 'low')}\n"
            f"📌 *Details:*\n{message.get('summary', 'No details provided')}\n\n"
            f"⚠️ *Recommendations:*\nInvestigate offending IP(s) and review SSH hardening."
        )

        return {
            "chat_id": self.data["chat_id"],
            "text": text,
            "parse_mode": "Markdown"
        }

        
    def _send(self, summary) -> None:
        """
        Send a formatted message to Telegram using the Bot API.

        This method constructs the payload for Telegram, applies formatting
        via `self.format(summary)`, and sends it using an HTTP POST request.

        Args:
            summary (dict or str): The message content to send. Usually a dict
                containing keys like 'status', 'risk_overview', and 'summary'.
                This is passed to `self.format()` to generate the final payload.

        Raises:
            URLError: If the request to Telegram fails.
            HTTPError: If Telegram returns an HTTP error code.

        Notes:
            - The message is sent using `application/x-www-form-urlencoded`.
            - Markdown formatting is enabled with `parse_mode=Markdown`.
            - Web page previews are disabled for safety.
            - Timeout for the request is set to 10 seconds.
        """
        api_url = f"https://api.telegram.org/bot{self.data['bot_token']}/sendMessage"
        data = urlencode({
            "chat_id": self.data["chat_id"],
            "text": f"{self.format(summary)['text']}",
            "disable_web_page_preview": "true",
            "parse_mode": "Markdown",
        }).encode("utf-8")

        req = Request(api_url, data=data, headers={"Content-Type": "application/x-www-form-urlencoded"})
        with urlopen(req, timeout=10) as resp:
            resp.read()
