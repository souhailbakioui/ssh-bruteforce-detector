from datetime import datetime
from typing import Tuple
import re


MONTHS = {
    "Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4,
    "May": 5, "Jun": 6, "Jul": 7, "Aug": 8,
    "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12,
}

def parse_timestamp(ts: str, current_year: int) -> Tuple[datetime, int, int]:
    """Parse 'Jan 10 07:38:57' into datetime using provided year.

    Returns (dt, month_index, year_used) to allow rollover handling externally.
    """
    try:
        if re.match(r"^\d{4}-\d{2}-\d{2}T", ts):
            iso = datetime.fromisoformat(ts)
            dt = iso.astimezone().replace(tzinfo=None)
            return dt, dt.month, dt.year
        parts = ts.split()
        month_str, day_str, time_str = parts[0], parts[1], parts[2]
        month_index = MONTHS.get(month_str, 1)
        dt = datetime.strptime(f"{month_str} {day_str} {time_str} {current_year}", "%b %d %H:%M:%S %Y")
        return dt, month_index, current_year
    except Exception:
        now = datetime.now()
        return now, now.month, now.year