import json
from typing import Any, Dict, Tuple


def try_parse_json(content: str) -> Tuple[bool, Dict[str, Any]]:
    try:
        return True, json.loads(content)
    except Exception:
        return False, {}


