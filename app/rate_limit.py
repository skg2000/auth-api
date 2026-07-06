"""
Minimal in-memory rate limiter for login attempts.

Trade-off note: this resets on process restart and doesn't scale across
multiple app instances. For production you'd back this with Redis
(e.g. INCR + EXPIRE) so counters are shared and durable. It's good
enough here to demonstrate the pattern and stop brute-force attempts
within a single process.
"""
import time
from threading import Lock

MAX_ATTEMPTS = 5
BLOCK_SECONDS = 5 * 60  # 5 minutes

_lock = Lock()
_attempts: dict[str, list[float]] = {}
_blocked_until: dict[str, float] = {}


def _key(identifier: str) -> str:
    return identifier.strip().lower()


def is_blocked(identifier: str) -> tuple[bool, int]:
    """Returns (blocked, seconds_remaining)."""
    key = _key(identifier)
    with _lock:
        until = _blocked_until.get(key)
        if until and until > time.time():
            return True, int(until - time.time())
        if until and until <= time.time():
            _blocked_until.pop(key, None)
            _attempts.pop(key, None)
        return False, 0


def record_failure(identifier: str) -> None:
    key = _key(identifier)
    now = time.time()
    with _lock:
        window = [t for t in _attempts.get(key, []) if now - t < BLOCK_SECONDS]
        window.append(now)
        _attempts[key] = window
        if len(window) >= MAX_ATTEMPTS:
            _blocked_until[key] = now + BLOCK_SECONDS


def record_success(identifier: str) -> None:
    key = _key(identifier)
    with _lock:
        _attempts.pop(key, None)
        _blocked_until.pop(key, None)
