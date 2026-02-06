from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

DEFAULT_PATTERNS = {
    "failed_password": r"^(?P<ts>(?:\d{4}-\d{2}-\d{2}T[0-9:.]+(?:Z|[+-][0-9]{2}:[0-9]{2})|\\w{3}\\s+\\d{1,2}\\s+\\d{2}:\\d{2}:\\d{2}))\\s+\\S+\\s+sshd.*Failed password.*from\\s+(?P<ip>\\d{1,3}(?:\\.\\d{1,3}){3})",
    "invalid_user": r"^(?P<ts>(?:\d{4}-\d{2}-\d{2}T[0-9:.]+(?:Z|[+-][0-9]{2}:[0-9]{2})|\\w{3}\\s+\\d{1,2}\\s+\\d{2}:\\d{2}:\\d{2}))\\s+\\S+\\s+sshd.*Invalid user.*from\\s+(?P<ip>\\d{1,3}(?:\\.\\d{1,3}){3})",
}

@dataclass
class NotificationChannel:
    name: str
    type: str
    enabled: bool = False
    data: Dict[str, Any] = field(default_factory=dict)

@dataclass
class DetectionConfig:
    log_path: str
    threshold_attempts: int = 5
    time_window_seconds: int = 60
    patterns: Optional[Dict[str, str]] = None

    output_save: bool = False
    output_path: Optional[str] = None
    offset_state_path: Optional[str] = None

    # Flexible notifications list
    notifications: List[NotificationChannel] = field(default_factory=list)


    @staticmethod
    def from_dict(cfg: dict) -> "DetectionConfig":
        log_path = cfg.get("log_path", "/var/log/auth.log")
        threshold = int(cfg.get("threshold_attempts", 5))
        window = int(cfg.get("time_window_seconds", 60))
        patterns = cfg.get("patterns") or DEFAULT_PATTERNS
        output = cfg.get("output", {})
        output_save = bool(output.get("save", True))
        output_path = output.get("path", "report.json") if output_save else None
        offset_state_path = output.get("offset_state_path", "./auth.offset.json") if output_save else None
        
        notifications_root = cfg.get("notifications", {})
        notifications_list: List[NotificationChannel] = []


        if isinstance(notifications_root, dict):
                for ch in notifications_root:
                    name = ch or "unknown"
                    ch_type = ch or name
                    enabled = bool(notifications_root[ch].get("enabled", False))
                    data = notifications_root[ch].get("data") or {}
                    notifications_list.append(NotificationChannel(name=name, type=ch_type, enabled=enabled, data=data))

        return DetectionConfig(
            log_path=log_path,
            threshold_attempts=threshold,
            time_window_seconds=window,
            patterns=patterns,
            output_save=output_save,
            output_path=output_path,
            offset_state_path=offset_state_path,
            notifications=notifications_list,
        )
