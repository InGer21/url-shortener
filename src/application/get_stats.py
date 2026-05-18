from datetime import datetime

from pydantic import BaseModel

from src.domain.ports import ClickRepository, URLRepository


class URLStatsResponse(BaseModel):
    original_url: str
    short_code: str
    created_at: datetime | None
    clicks: int
    is_active: bool
    total_click_events: int


class GetURLStatsUseCase:
    def __init__(self, url_repo: URLRepository, click_repo: ClickRepository) -> None:
        self._url_repo = url_repo
        self._click_repo = click_repo

    def execute(self, short_code: str) -> URLStatsResponse:
        url = self._url_repo.get_by_code(short_code)
        if url is None or url.id is None:
            raise ValueError("Short URL not found")

        click_count = self._click_repo.get_click_count(url.id)

        return URLStatsResponse(
            original_url=url.original_url,
            short_code=url.short_code,
            created_at=url.created_at,
            clicks=url.clicks,
            is_active=url.is_active,
            total_click_events=click_count,
        )
