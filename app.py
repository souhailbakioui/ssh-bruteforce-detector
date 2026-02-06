
import json
import os
import sys
from cli import parse_args
from config import load_config
from classes import DetectionConfig
from core.runner import detect_bruteforce



def main():

    args = parse_args()

    if args.config is not None:
        config_path = args.config
    else:
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        config_path = os.path.join(BASE_DIR, "config.yaml")
    
    try:
        raw_cfg = load_config(config_path)
        cfg = DetectionConfig.from_dict(raw_cfg)
        
        if args.threshold is not None:
            cfg.threshold_attempts = args.threshold

        since_seconds = args.since_seconds
        if since_seconds is None and getattr(args, "since_hours", None) is not None:
            since_seconds = max(0, args.since_hours * 3600)
        
        detect_bruteforce(
            cfg,
            override_output=args.output,
            is_notify=args.notify,
            dry_run=bool(args.dry_run),
            is_quiet=bool(args.quiet),
            since_seconds=since_seconds,
            offset_state_path=args.offset_state,
            ignore_offset=args.ignore_offset
        )


    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON config file: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
