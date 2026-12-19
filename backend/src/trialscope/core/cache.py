from threading import RLock
from time import monotonic
from typing import Generic, TypeVar

T = TypeVar("T")


class TTLCache(Generic[T]):
    def __init__(self, ttl_seconds: int = 300, max_entries: int = 256) -> None:
        self._ttl_seconds = max(ttl_seconds, 0)
        self._max_entries = max(max_entries, 1)
        self._entries: dict[str, tuple[float, T]] = {}
        self._lock = RLock()

    def get(self, key: str) -> T | None:
        if self._ttl_seconds == 0:
            return None
        with self._lock:
            entry = self._entries.get(key)
            if entry is None:
                return None
            expires_at, value = entry
            if expires_at <= monotonic():
                self._entries.pop(key, None)
                return None
            return value

    def set(self, key: str, value: T) -> None:
        if self._ttl_seconds == 0:
            return
        with self._lock:
            now = monotonic()
            expired = [item_key for item_key, (expires_at, _) in self._entries.items() if expires_at <= now]
            for item_key in expired:
                self._entries.pop(item_key, None)
            if key not in self._entries and len(self._entries) >= self._max_entries:
                oldest_key = min(self._entries, key=lambda item_key: self._entries[item_key][0])
                self._entries.pop(oldest_key, None)
            self._entries[key] = (now + self._ttl_seconds, value)

    def clear(self) -> None:
        with self._lock:
            self._entries.clear()
