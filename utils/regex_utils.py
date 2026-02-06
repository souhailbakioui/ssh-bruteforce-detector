import re
from typing import Optional, Dict


def compile_patterns(patterns: Optional[Dict[str, Optional[str]]]) -> Dict[str, re.Pattern]:
    compiled = {}
    for k, v in (patterns or {}).items():
        if not v:
            continue
        try:
            compiled[k] = re.compile(v)
        except re.error as e:
            raise ValueError(f"Invalid regex for pattern '{k}': {e}")
    return compiled