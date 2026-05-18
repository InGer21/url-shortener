from datetime import datetime, timezone

from src.domain.entities import ClickEvent, ShortURL
from src.domain.ports import CacheService, ClickRepository, URLRepository


class ResolveURLUseCase:
    def __init__(
        self,
        url_repo: URLRepository,
        click_repo: ClickRepository,
        cache: CacheService | None = None,
    ) -> None:
        self._url_repo = url_repo
        self._click_repo = click_repo
        self._cache = cache

    def execute(
        self,
        short_code: str,
        ip_address: str,
        user_agent: str,
        referer: str | None = None,
    ) -> str:
        url: ShortURL | None = self._url_repo.get_by_code(short_code)

        if url is None:
            raise ValueError("Short URL not found")

        cached = self._cache.get(f"url:{short_code}") if self._cache else None

        if cached:
            original_url: str = cached
        else:
            if not url.is_active:
                raise ValueError("Short URL is disabled")

            if url.expires_at and url.expires_at < datetime.now(timezone.utc):
                raise ValueError("Short URL has expired")

            original_url = url.original_url

            if self._cache:
                self._cache.set(f"url:{short_code}", original_url)

        self._track_click(
            short_url_id=url.id,
            ip_address=ip_address,
            user_agent=user_agent,
            referer=referer,
        )

        self._url_repo.increment_clicks(short_code)

        return original_url

    def _track_click(
        self,
        short_url_id: int,
        ip_address: str,
        user_agent: str,
        referer: str | None,
    ) -> None:
        click = ClickEvent(
            short_url_id=short_url_id,
            timestamp=datetime.now(timezone.utc),
            ip_address=ip_address,
            user_agent=user_agent,
            referer=referer,
        )
        self._click_repo.save(click)
