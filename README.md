# SSH Brute-force Detector

[![MIT License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/release/python-380/)

A lightweight Python tool that detects SSH brute-force activity by analyzing Linux authentication logs. It is detection-only: it does not block IPs, modify firewall rules, or change any system configuration.
> **🌐 Live Documentation & Interactive Guide:** [View Live Website](https://souhailbakioui.github.io/ssh-bruteforce-detector/)

## What It Does

- Reads `/var/log/auth.log` (configurable)
- Detects failed SSH login attempts (`Failed password`, `Invalid user`)
- Aggregates failed attempts by source IP
- Applies a configurable threshold (default: 5 attempts within 60 seconds)
- Identifies suspicious IP addresses
- Generates a structured JSON report printed to stdout and optionally saved to `report.json`
- Optional: sends a Telegram alert when suspicious IPs are detected (detection-only notification)

## Key Principles

- Detection-only (no mitigation actions)
- Clean, readable Python
- Uses standard libraries where possible
- Handles errors gracefully (missing log file, permissions)

## Project Structure

```
bruteforce-detector/
├── classes/
│   ├── IPStats.py
│   ├── __init__.py
│   └── detector.py
├── core/
│   └── runner.py
├── notification/
│   ├── __init__.py
│   ├── base.py
│   ├── email.py
│   ├── provider.py
│   ├── smtp.py
│   ├── telegram.py
│   └── webhook.py
├── utils/
│   ├── __init__.py
│   ├── file_utils.py
│   ├── format_utils.py
│   ├── regex_utils.py
│   └── time_utils.py
├── .gitignore
├── README.md
├── app.py
├── cli.py
├── config.py
├── config.yaml
├── requirements.txt
└── risk.py
```

## Installation

```bash
python -m venv .venv
source .venv/bin/activate        # Linux/macOS
# On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Configuration

Edit `config.yaml` (YAML) or use a JSON config. Example `config.yaml`:

```yaml
log_path: "/var/log/auth.log"
threshold_attempts: 5
time_window_seconds: 60
output:
  save: true
  path: "report.json"
notifications:
  webhook:
    name: "slack_alert"
    enabled: false
    data:
      webhook_url: ""

  telegram:
    name: "telegram_alert"
    enabled: false
    data:
      bot_token: ""
      chat_id: ""

  smtp:
    name: "email_alert"
    enabled: false
    data:
      smtp_server: ""
      smtp_port: 587
      smtp_user: ""
      smtp_password: ""
      from_email: "alerts@example.com"
      to_email:
        - "admin1@example.com"
        - "admin2@example.com"
      use_tls: true
patterns:
  failed_password: '^(?P<ts>(?:\d{4}-\d{2}-\d{2}T[0-9:.]+(?:Z|[+-][0-9]{2}:[0-9]{2})|\w{3}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2}))\s+\S+\s+sshd.*Failed password.*from\s+(?P<ip>\d{1,3}(?:\.\d{1,3}){3})'
  invalid_user: '^(?P<ts>(?:\d{4}-\d{2}-\d{2}T[0-9:.]+(?:Z|[+-][0-9]{2}:[0-9]{2})|\w{3}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2}))\s+\S+\s+sshd.*Invalid user.*from\s+(?P<ip>\d{1,3}(?:\.\d{1,3}){3})'
```

Advanced (optional): override regex patterns used to parse logs.

## Usage

- Basic run (uses `config.yaml`):

```bash
python app.py
```

- Specify a config file:

```bash
python app.py --config /path/to/config.yaml
```

- Override output path or run dry-run:

```bash
python app.py --output ./report.json
python app.py --dry-run
```

- Override threshold or window via CLI:

```bash
python app.py --threshold 10
```

- Enable Telegram alerts via CLI override:

```bash
python app.py --notify
```

### Read Only New Lines

- Maintain state to process only appended log lines:

```bash
python app.py --offset-state /var/lib/bruteforce-detector/auth.offset.json
```

- Safe across rotations; the tool resets if inode/size changes.

### Limit Analysis Period

- Consider only recent entries:

```bash
python app.py --since-seconds 120
python app.py --since-hours 24
```

### Flexible Notifications (Telegram, Webhook, etc.)

- Configuration supports multiple channels with type and provider data:

```yaml
notifications:
  telegram:
    name: telegram-main
    enabled: true
    data:
      bot_token: "<bot_token>"
      chat_id: "<chat_id>"^

  webhook:
    name: slack
    enabled: true
    data:
      webhook_url: "https://hooks.slack.com/services/XXX/YYY/ZZZ"

  smtp:
    name: email_alert
    enabled: false
    data:
      smtp_host: "smtp.example.com"
      smtp_port: 587
      smtp_user: "user@example.com"
      smtp_pass: "password"
      from: "noreply@example.com"
      to: ["ops@example.com", "security@example.com"]
      use_starttls: true
```

- Supported types:
  - telegram: requires bot_token and chat_id
  - slack: requires webhook_url; sends the alert as text
  - webhook: requires url; optional headers; sends JSON payload with summary and full report
  - email: SMTP settings required; subject_prefix optional

## Example JSON Output

```json
{
  "timestamp": "2024-01-10T12:00:00Z",
  "log_path": "/var/log/auth.log",
  "total_failed_attempts": 37,
  "threshold_attempts": 5,
  "time_window_seconds": 60,
  "suspicious_ips": [
    {
      "ip": "198.51.100.23",
      "attempts_in_window": 12,
      "total_attempts": 20,
      "risk_level": "high"
    },
    {
      "ip": "203.0.113.11",
      "attempts_in_window": 7,
      "total_attempts": 9,
      "risk_level": "medium"
    }
  ]
}
```

## Cron Job Setup

To run the brute-force detector periodically, you can set up a cron job. Here’s an example of how to configure it to run every 5 minutes:

1.  Open your crontab for editing:

    ```bash
    crontab -e
    ```

2.  Add the following line to the file. Make sure to replace `/path/to/your/project` with the absolute path to this project's directory.

    ```cron
    */5 * * * * /usr/bin/python3 /path/to/your/project/app.py --config /path/to/your/project/config.yaml >> /path/to/your/project/cron.log 2>&1
    ```

    **Explanation:**
    - `*/5 * * * *`: Runs the command every 5 minutes.
    - `/usr/bin/python3`: The path to your Python 3 interpreter. Use `which python3` to find the correct path.
    - `/path/to/your/project/app.py`: The absolute path to the main application script.
    - `--config /path/to/your/project/config.yaml`: Specifies the configuration file.
    - `>> /path/to/your/project/cron.log 2>&1`: Redirects both standard output and standard error to a log file named `cron.log` within your project directory. This is useful for debugging.

3.  Save and close the crontab file. The cron job is now active.

## Notes

- Year is not present in typical `/var/log/auth.log`; this tool infers it and handles simple rollover heuristics.
- The report ranks suspicious IPs by peak attempts within the configured window.
- Telegram alerts use Python's standard `urllib` to avoid extra dependencies.
- This project is suitable for a public GitHub repository demonstrating Linux log parsing, detection logic, and clean Python engineering.

## Demo

![Demo GIF](assets/demo.gif)

## Contributing

Contributions are welcome! Please see the [CONTRIBUTING.md](CONTRIBUTING.md) file for guidelines on how to get started.

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

## CLI Flags

- --config, -c: path to YAML/JSON config (default: config.yaml)
- --output, -o: path to save JSON report (overrides config output.path)
- --dry-run: print report to stdout only; do not write or notify
- --quiet, -q: Do not print anything to console
- --threshold: override threshold_attempts from config
- --notify: enable all configured notification channels
- --offset-state: JSON file to track processed offset for incremental reads
- --since-seconds: limit analysis to last N seconds
- --since-hours: limit analysis to last N hours (converted to seconds)
- --ignore-offset: ignore the offset state and process logs from the beginning

## Log Formats Supported

- ISO-8601 journalctl/syslog timestamps:
  - 2026-01-27T13:33:07.069892+01:00 HOST sshd[8299]: Failed password for USER from 172.27.48.1 port 44376 ssh2
- Classic syslog timestamps:
  - Jan 10 07:38:57 HOST sshd[8299]: Invalid user foo from 203.0.113.42 port 12345

## Configuration Keys Explained

- log_path: path to authentication log
- threshold_attempts: attempts within window to mark IP suspicious
- time_window_seconds: sliding window size for per-IP counting
- output.save: whether to write report to disk
- output.path: file path for saved report
- notifications.channels: list of notification channels
- patterns.failed_password: regex to match failed password entries
- patterns.invalid_user: regex to match invalid user entries

## Report Fields

- timestamp: ISO-8601 UTC time when the report was generated
- log_path: path of the analyzed log
- total_failed_attempts: total failed login attempts in the run
- threshold_attempts: attempts required to mark an IP suspicious within a window
- time_window_seconds: sliding window size used for per-IP counting
- suspicious_ips: list of IPs exceeding the threshold in any window, including:
  - ip, attempts_in_window, total_attempts, risk_level
- status: overall state (no_failed_attempts | failed_attempts_below_threshold | suspicious_activity)
- summary: human-readable summary
- unique_failed_ip_count: number of IPs with any failures
- max_attempts_in_window: peak attempts observed in a single window across IPs
- risk_overview: overall risk level
- top_offender: most severe IP by attempts_in_window (or null)
- recommendations: operational guidance based on findings
- analysis_window_seconds: if set, period limit applied (e.g., 86400 for 24h), otherwise null

## Risk Levels

- low: attempts_in_window < 2 × threshold
- medium: attempts_in_window ≥ 2 × threshold
- high: attempts_in_window ≥ 3 × threshold
