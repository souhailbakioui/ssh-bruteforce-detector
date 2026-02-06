from dataclasses import dataclass, field
from typing import Deque
from collections import deque
from datetime import datetime

@dataclass
class IPStats:
    total_attempts: int = 0
    timestamps: Deque[datetime] = field(default_factory=deque)
    max_window_count: int = 0