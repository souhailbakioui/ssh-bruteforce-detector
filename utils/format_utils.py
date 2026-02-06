from datetime import datetime,timezone
from typing import Optional


def format_coverage(seconds: Optional[int]) -> str:
    if seconds is None or seconds <= 0:
        return ""
    if seconds % 3600 == 0:
        return f" in the last {seconds // 3600}h"
    if seconds % 60 == 0:
        return f" in the last {seconds // 60}m"
    return f" in the last {seconds}s"


def format_report_summary(
    total_failed_attempts: int,
    since_seconds: Optional[int],
    suspicious: Optional[list] = None,
    status: str = "completed",
    summary: str = "",
    unique_failed_ip_count: int = 0,
    max_attempts_in_window: int = 0,
    risk_overview: Optional[dict] = None,
    top_offender: Optional[dict] = None,
    recommendations: Optional[list] = None,
    log_path: str = "",
    threshold_attempts: int = 0,
    time_window_seconds: int = 0,
) :
    result = {
            "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "log_path": log_path,
            "total_failed_attempts": total_failed_attempts,
            "threshold_attempts": threshold_attempts,
            "time_window_seconds": time_window_seconds,
            "suspicious_ips": sorted(suspicious, key=lambda x: (-x["attempts_in_window"], x["ip"])),
            "status": status,
            "summary": summary,
            "unique_failed_ip_count": unique_failed_ip_count,
            "max_attempts_in_window": max_attempts_in_window,
            "risk_overview": risk_overview,
            "top_offender": top_offender,
            "recommendations": recommendations,
            "analysis_window_seconds": since_seconds if since_seconds is not None else None,
        }
    
    return result

    