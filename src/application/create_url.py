import secrets
import string

from src.domain.entities import ShortURL
from src.domain.ports import CacheService, URLRepository


class CreateShortURLUseCase:
    def __init__(self, url_repo: URLRepository, cache: CacheService | None = None):
        self._url_repo = url_repo
        self._cache = cache

    def execute(
        self, original_url: str, custom_code: str | None = None
    ) -> ShortURL:
        if custom_code is not None:
            existing = self._url_repo.get_by_code(custom_code)
            if existing is not None:
                raise ValueError("Custom code already in use")
            code = custom_code
        else:
            code = self._generate_code()

        short_url = ShortURL(original_url=original_url, short_code=code)
        saved = self._url_repo.save(short_url)

        if self._cache is not None:
            self._cache.set(f"url:{code}", saved.original_url, ttl=3600)

        return saved

    def _generate_code(self, length: int = 6) -> str:
        alphabet = string.ascii_letters + string.digits
        return "".join(secrets.choice(alphabet) for _ in range(length))
