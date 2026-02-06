import argparse


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="SSH brute-force detection (detection-only)")
    parser.add_argument("--config", "-c", help="Path to config file (YAML or JSON)")
    parser.add_argument("--output", "-o", help="Optional output path to save JSON report")
    parser.add_argument("--dry-run", action="store_true", help="Parse and print to stdout only; do not write report file")
    parser.add_argument("--quiet", "-q",action="store_true",help="Do not print anything to console")
    parser.add_argument("--threshold", type=int, help="Override threshold attempts within window")
    parser.add_argument("--notify", action="store_true", help="Enable Telegram notifications (uses config values)")
    parser.add_argument("--offset-state", help="Path to JSON state file to read only new log lines")
    parser.add_argument("--since-seconds", type=int, help="Only consider log entries within the last N seconds")
    parser.add_argument("--since-hours", type=int, help="Only consider log entries within the last N hours")
    parser.add_argument("--ignore-offset", action="store_true", help="Ignore the offset state and process logs from the beginning")
    parser.add_argument("--offset_state", default="auth.offset.json", help="Path to offset state file")
    return parser.parse_args()


