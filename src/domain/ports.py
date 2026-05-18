from abc import ABC, abstractmethod

from src.domain.entities import ClickEvent, ShortURL


class URLRepository(ABC):

    @abstractmethod
    def save(self, url: ShortURL) -> ShortURL:
        ...

    @abstractmethod
    def get_by_code(self, code: str) -> ShortURL | None:
        ...

    @abstractmethod
    def get_by_id(self, id: int) -> ShortURL | None:
        ...

    @abstractmethod
    def exists_by_original_url(self, url: str) -> bool:
        ...

    @abstractmethod
    def list_all(self) -> list[ShortURL]:
        ...

    @abstractmethod
    def increment_clicks(self, code: str) -> None:
        ...


class ClickRepository(ABC):

    @abstractmethod
    def save(self, click: ClickEvent) -> ClickEvent:
        ...

    @abstractmethod
    def get_by_short_url(self, short_url_id: int) -> list[ClickEvent]:
        ...

    @abstractmethod
    def get_click_count(self, short_url_id: int) -> int:
        ...


class CacheService(ABC):

    @abstractmethod
    def get(self, key: str) -> str | None:
        ...

    @abstractmethod
    def set(self, key: str, value: str, ttl: int = 3600) -> None:
        ...

    @abstractmethod
    def delete(self, key: str) -> None:
        ...


class RateLimiter(ABC):

    @abstractmethod
    def check_rate_limit(self, key: str, max_requests: int, window_seconds: int) -> bool:
        ...
