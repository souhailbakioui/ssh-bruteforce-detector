import os
import json
from typing import Optional, Tuple

def save_offset_state(path: Optional[str], data: dict) -> None:
    if not path:
        return
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except Exception:
        pass
    
    
    
def load_offset_state(path: Optional[str]) -> Optional[dict]:
    if not path:
        return None
    try:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        return None
    return None


def get_file_id_and_size(path: str) -> Tuple[str, int]:
    st = os.stat(path)
    return f"{st.st_dev}:{st.st_ino}", st.st_size

def save_rapport(path: Optional[str], data: dict) -> None:
    if not path:
        return
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)
    except Exception as e:
        print(f"Warning: Could not save report to '{path}': {e}")
        pass
