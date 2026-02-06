import json
import os
try:
    import yaml  # type: ignore
except Exception:
    yaml = None


def load_config(path: str) -> dict:
    """Load configuration from YAML or JSON. Fails clearly if YAML requested without PyYAML."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"Config file not found: {path}")

    _, ext = os.path.splitext(path)
    ext = ext.lower()
    with open(path, "r", encoding="utf-8") as f:
        if ext in {".yaml", ".yml"}:
            if yaml is None:
                raise RuntimeError(
                    "YAML config requested but PyYAML is not installed. Install with: pip install PyYAML"
                )
            return yaml.safe_load(f) or {}
        elif ext == ".json":
            return json.load(f)
        else:
            raise ValueError("Unsupported config format. Use YAML (.yaml/.yml) or JSON (.json)")

