from __future__ import annotations
import sys
import json
from typing import Optional, Dict
from collections import defaultdict
from datetime import datetime
from classes import (
    DetectionConfig,
    IPStats,
)

from utils import *
from risk import risk_level
from notification.provider import NotificationProvider

def detect_bruteforce(
    cfg: DetectionConfig,
    override_output: Optional[str] = None,
    dry_run: bool = False,
    is_notify: bool = False,
    is_quiet: bool = False,
    since_seconds: Optional[int] = None,
    offset_state_path: Optional[str] = None,
    ignore_offset: bool = False,
) -> dict:
    patterns = compile_patterns(cfg.patterns)
    failed_password = patterns.get("failed_password")
    invalid_user = patterns.get("invalid_user")
    stats: Dict[str, IPStats] = defaultdict(IPStats)
    total_failed_attempts = 0

    # Track year rollover as logs omit year
    current_year = datetime.now().year
    last_month_index = None
    
    print(f"Starting SSH brute-force detection on log: {cfg.log_path} at {datetime.now()}")

    try:
        start_offset = 0
        log_path = cfg.log_path
        current_file_id, current_size = get_file_id_and_size(log_path)
        
        # Use the offset_state_path from the arguments if provided, otherwise from the config
        final_offset_state_path = offset_state_path or cfg.offset_state_path
        if not ignore_offset and final_offset_state_path:
            state = load_offset_state(final_offset_state_path)
            if state and state.get("file_id") == current_file_id:
                prev_offset = int(state.get("offset", 0))
                
                if 0 <= prev_offset <= current_size:
                    start_offset = prev_offset
                
        with open(log_path, "r", encoding="utf-8", errors="ignore") as f:
            if start_offset:
                try:
                    f.seek(start_offset)
                except Exception:
                    pass
            for line in f:
                m = None
                if failed_password:
                    m = failed_password.search(line)
                if not m and invalid_user:
                    m = invalid_user.search(line)
                if not m:
                    continue

                ts_str = m.group("ts")
                ip = m.group("ip")
                dt, month_index, used_year = parse_timestamp(ts_str, current_year)

                # Heuristic year rollover: if month decreases, assume next year
                if last_month_index is not None and month_index < last_month_index:
                    current_year += 1
                    dt, month_index, used_year = parse_timestamp(ts_str, current_year)
                last_month_index = month_index

                if since_seconds is not None:
                    now_local = datetime.now()
                    if (now_local - dt).total_seconds() > since_seconds:
                        continue

                # Update per-IP statistics with sliding window
                ip_stat = stats[ip]
                ip_stat.total_attempts += 1
                total_failed_attempts += 1
                ip_stat.timestamps.append(dt)

                # Evict timestamps outside window
                window_seconds = cfg.time_window_seconds
                while ip_stat.timestamps and (dt - ip_stat.timestamps[0]).total_seconds() > window_seconds:
                    ip_stat.timestamps.popleft()
                # Update maximum count seen in any window
                ip_stat.max_window_count = max(ip_stat.max_window_count, len(ip_stat.timestamps))
            end_offset = 0
            try:
                end_offset = f.tell()
            except Exception:
                end_offset = 0
        if not ignore_offset and final_offset_state_path:
            save_offset_state(final_offset_state_path, {"file_id": current_file_id, "offset": end_offset})
    except FileNotFoundError:
        print(f"Error: Log file not found: {log_path}", file=sys.stderr)
        sys.exit(1)
    except PermissionError:
        print(f"Error: Permission denied reading log file: {log_path}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: Unexpected failure reading/parsing logs: {e}", file=sys.stderr)
        sys.exit(1)
        
    try:
        suspicious = get_suspicious_ips(cfg, stats)
        report = analyze_ssh_failed_attempts(
            cfg,
            stats,
            since_seconds,
            suspicious,
            total_failed_attempts,
        )
        if not is_quiet:
            print(json.dumps(report, indent=2))
        
        handle_save_rapport(cfg, override_output, report,dry_run)        
        
        if not dry_run and is_notify and report.get("suspicious_ips"):
            handle_send_notifications(cfg,report)
        
        return report
    
    except Exception as e:
        print(f"Error: Unexpected failure during analysis/reporting: {e}", file=sys.stderr)
        sys.exit(1)



def get_suspicious_ips(cfg: DetectionConfig, stats: defaultdict[str, IPStats]) -> list:
    """Extract suspicious IPs from a report dictionary."""
    suspicious = []
    for ip, s in stats.items():
        if s.max_window_count >= cfg.threshold_attempts:
            suspicious.append({
                "ip": ip,
                "attempts_in_window": s.max_window_count,
                "total_attempts": s.total_attempts,
                "risk_level": risk_level(s.max_window_count, cfg.threshold_attempts),
            })
            
    return suspicious


def analyze_ssh_failed_attempts(
    cfg: DetectionConfig,
    stats: defaultdict[str, IPStats],
    since_seconds: Optional[int] = None,
    suspicious: Optional[list] = None,
    total_failed_attempts: int = 0,
) :
    """Analyze SSH failed attempts and generate a report dictionary."""
    try:
        unique_failed_ip_count = len(stats)
        max_attempts_in_window = max((s.max_window_count for s in stats.values()), default=0)
        top_offender = (sorted(suspicious, key=lambda x: (-x["attempts_in_window"], x["ip"]))[0] if suspicious else None)
        coverage_hint = format_coverage(since_seconds)
        
        if total_failed_attempts == 0:
            status = "no_failed_attempts"
            summary = f"No failed SSH login attempts observed{coverage_hint}."
            risk_overview = "none"
            recommendations = "No action required."
        elif not suspicious:
            status = "failed_attempts_below_threshold"
            summary = (
                f"Failed attempts observed across {unique_failed_ip_count} IP(s){coverage_hint}, "
                f"none exceeded {cfg.threshold_attempts} within {cfg.time_window_seconds}s."
            )
            risk_overview = "low"
            recommendations = "Continue monitoring. Consider tightening SSH hardening if background noise increases."
        else:
            status = "suspicious_activity"
            risk_overview = top_offender["risk_level"] if top_offender else "low"
            summary = (
                f"Suspicious activity{coverage_hint}: {len(suspicious)} IP(s) exceeded the threshold "
                f"({cfg.threshold_attempts} in {cfg.time_window_seconds}s). Top offender {top_offender['ip']} "
                f"with {top_offender['attempts_in_window']} attempts (risk: {top_offender['risk_level']})."
            )
            recommendations = "Investigate offending IP(s). Review SSH hardening and access controls. Consider alerting."
        
        return format_report_summary(total_failed_attempts,since_seconds,suspicious,status,summary,unique_failed_ip_count,cfg.threshold_attempts,cfg.time_window_seconds,max_attempts_in_window,risk_overview,top_offender,recommendations,cfg.log_path)
        
    except Exception as e:
        print(f"Error: Analysis of failed attempts failed: {e}", file=sys.stderr)
        sys.exit(1)


def handle_save_rapport(cfg: DetectionConfig,override_output: Optional[str], report: dict ,dry_run: bool) -> None:
    """Handle saving the report to a file if configured."""
    output_path = override_output or cfg.output_path
    if (cfg.output_save or override_output) and not dry_run and output_path:
        try:
            save_rapport(output_path, report)
        except Exception as e:
            print(f"Warning: Could not save report to '{output_path}': {e}", file=sys.stderr)
            

def handle_send_notifications(cfg: DetectionConfig, report: dict) -> None:
    """Handle sending notifications via enabled channels."""
    try:
        top = report["suspicious_ips"][0]
        message = {
            "summary": (
            f"SSH brute-force alert\n"
            f"Threshold: {cfg.threshold_attempts} in {cfg.time_window_seconds}s\n"
            f"Total failed: {report.get('total_failed_attempts', 0)}\n"
            f"Suspicious IPs: {len(report['suspicious_ips'])}\n"
            f"Top: {top['ip']} ({top['attempts_in_window']} attempts, {top['risk_level']})"
        ),
        "risk_overview": top["risk_level"],
        "status": "suspicious",
        }

        for ch in getattr(cfg, "notifications", []):
            if not ch.enabled:
                continue

            notification = NotificationProvider()
            notification.send(ch.type,ch.data,message)
        
            
    except Exception as e:
        print(f"Warning: Notification dispatch failed: {e}", file=sys.stderr)      