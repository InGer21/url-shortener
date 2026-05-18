from typing import cast

from redis import Redis

from src.config import settings
from src.domain.ports import CacheService, RateLimiter


class RedisCacheService(CacheService):
    def __init__(self) -> None:
        self.client = Redis.from_url(settings.redis_url, decode_responses=True)

    def get(self, key: str) -> str | None:
        return cast("str | None", self.client.get(key))

    def set(self, key: str, value: str, ttl: int = 3600) -> None:
        self.client.setex(key, ttl, value)

    def delete(self, key: str) -> None:
        self.client.delete(key)


class RedisRateLimiter(RateLimiter):
    def __init__(self, client: Redis) -> None:
        self.client = client

    def check_rate_limit(self, key: str, max_requests: int, window_seconds: int) -> bool:
        count = cast(int, self.client.incr(key))
        if count == 1:
            self.client.expire(key, window_seconds)
        return count <= max_requests
