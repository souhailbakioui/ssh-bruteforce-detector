from abc import ABC, abstractmethod

class Notification(ABC):
    def __init__(self, type: str, data: dict):
        self.type = type
        self.data = data

    def send(self) -> None:
        payload = self.format()
        self._send(payload)

    @abstractmethod
    def format(self) -> dict:
        pass

    @abstractmethod
    def _send(self, payload: dict) -> None:
        pass
