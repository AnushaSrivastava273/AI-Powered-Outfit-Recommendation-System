from typing import Any, Optional, Dict
import time

class SimpleCache:
    def __init__(self):
        self._cache: Dict[str, Dict[str, Any]] = {}

    def get(self, key: str) -> Optional[Any]:
        if key in self._cache:
            entry = self._cache[key]
            if entry["expiry"] > time.time():
                return entry["value"]
            else:
                del self._cache[key]
        return None

    def set(self, key: str, value: Any, ttl: int = 3600):
        self._cache[key] = {
            "value": value,
            "expiry": time.time() + ttl
        }

cache = SimpleCache()
