import functools
import time

from .logger import get_logger

log = get_logger()


def retry(max_attempts: int = 3, backoff_seconds: float = 2):
    """Retry a function with exponential backoff."""
    def decorator(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            for attempt in range(1, max_attempts + 1):
                try:
                    return fn(*args, **kwargs)
                except Exception as exc:
                    if attempt == max_attempts:
                        log.error("%s failed after %d attempts: %s", fn.__name__, attempt, exc)
                        raise
                    wait = backoff_seconds * (2 ** (attempt - 1))
                    log.warning("%s attempt %d failed (%s); retrying in %.1fs",
                                fn.__name__, attempt, exc, wait)
                    time.sleep(wait)
        return wrapper
    return decorator
