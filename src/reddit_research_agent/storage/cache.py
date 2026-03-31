"""Disk-based caching with TTL support using diskcache."""

import hashlib
import json
from pathlib import Path
from typing import Any, Callable

from diskcache import Cache

from ..core.config import Settings
from ..core.exceptions import CacheError


class CacheService:
    """Persistent disk-based cache with TTL support."""

    def __init__(self, cache_dir: Path | None = None):
        """Initialize cache service."""
        if cache_dir is None:
            settings = Settings()
            cache_dir = settings.cache_dir

        cache_dir.mkdir(parents=True, exist_ok=True)
        try:
            self.cache = Cache(str(cache_dir))
        except Exception as e:
            raise CacheError(f"Failed to initialize cache: {e}") from e

    def _make_key(self, prefix: str, **kwargs: Any) -> str:
        """Generate a deterministic cache key from parameters."""
        # Sort kwargs for consistent key generation
        sorted_params = json.dumps(kwargs, sort_keys=True)
        param_hash = hashlib.md5(sorted_params.encode()).hexdigest()[:8]
        return f"{prefix}:{param_hash}"

    def get(self, key: str) -> Any | None:
        """Get a value from cache."""
        try:
            return self.cache.get(key)
        except Exception as e:
            raise CacheError(f"Failed to get cache key {key}: {e}") from e

    def set(self, key: str, value: Any, ttl: int | None = None) -> None:
        """Set a value in cache with optional TTL (in seconds)."""
        try:
            self.cache.set(key, value, expire=ttl)
        except Exception as e:
            raise CacheError(f"Failed to set cache key {key}: {e}") from e

    def delete(self, key: str) -> None:
        """Delete a key from cache."""
        try:
            self.cache.delete(key)
        except Exception as e:
            raise CacheError(f"Failed to delete cache key {key}: {e}") from e

    def clear(self) -> None:
        """Clear all cached data."""
        try:
            self.cache.clear()
        except Exception as e:
            raise CacheError(f"Failed to clear cache: {e}") from e

    def get_or_fetch(
        self, key: str, fetch_fn: Callable[[], Any], ttl: int | None = None
    ) -> Any:
        """Get from cache or fetch and cache if not present."""
        cached = self.get(key)
        if cached is not None:
            return cached

        # Fetch and cache
        result = fetch_fn()
        self.set(key, result, ttl=ttl)
        return result

    def stats(self) -> dict[str, Any]:
        """Get cache statistics."""
        try:
            return {
                "size": len(self.cache),
                "volume": self.cache.volume(),
                "directory": str(self.cache.directory),
            }
        except Exception as e:
            raise CacheError(f"Failed to get cache stats: {e}") from e

    def close(self) -> None:
        """Close the cache."""
        try:
            self.cache.close()
        except Exception as e:
            raise CacheError(f"Failed to close cache: {e}") from e


# Global cache instance
_cache_service: CacheService | None = None


def get_cache() -> CacheService:
    """Get the global cache service instance (singleton pattern)."""
    global _cache_service
    if _cache_service is None:
        _cache_service = CacheService()
    return _cache_service
