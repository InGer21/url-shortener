from fastapi import Depends
from sqlalchemy.orm import Session

from src.application.create_url import CreateShortURLUseCase
from src.application.get_stats import GetURLStatsUseCase
from src.application.resolve_url import ResolveURLUseCase
from src.infrastructure.cache.redis_cache import RedisCacheService
from src.infrastructure.database import get_db
from src.infrastructure.db.repositories import SQLClickRepository, SQLURLRepository

_cache_service: RedisCacheService | None = None


def get_cache() -> RedisCacheService:
    global _cache_service
    if _cache_service is None:
        _cache_service = RedisCacheService()
    return _cache_service


def get_url_repo(db: Session = Depends(get_db)) -> SQLURLRepository:
    return SQLURLRepository(db)


def get_click_repo(db: Session = Depends(get_db)) -> SQLClickRepository:
    return SQLClickRepository(db)


def get_create_url_uc(
    url_repo=Depends(get_url_repo),
    cache=Depends(get_cache),
) -> CreateShortURLUseCase:
    return CreateShortURLUseCase(url_repo=url_repo, cache=cache)


def get_resolve_url_uc(
    url_repo=Depends(get_url_repo),
    click_repo=Depends(get_click_repo),
    cache=Depends(get_cache),
) -> ResolveURLUseCase:
    return ResolveURLUseCase(url_repo=url_repo, click_repo=click_repo, cache=cache)


def get_url_stats_uc(
    url_repo=Depends(get_url_repo),
    click_repo=Depends(get_click_repo),
) -> GetURLStatsUseCase:
    return GetURLStatsUseCase(url_repo=url_repo, click_repo=click_repo)
