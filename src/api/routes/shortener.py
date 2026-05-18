from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl

from src.api.dependencies import get_create_url_uc, get_resolve_url_uc, get_url_stats_uc
from src.application.create_url import CreateShortURLUseCase
from src.application.get_stats import GetURLStatsUseCase, URLStatsResponse
from src.application.resolve_url import ResolveURLUseCase
from src.config import settings

router = APIRouter()


class ShortenRequest(BaseModel):
    url: HttpUrl
    custom_code: str | None = None


class ShortenResponse(BaseModel):
    short_code: str
    short_url: str
    original_url: str


@router.post("/api/shorten", response_model=ShortenResponse)
def shorten(
    body: ShortenRequest,
    uc: CreateShortURLUseCase = Depends(get_create_url_uc),
) -> ShortenResponse:
    try:
        result = uc.execute(
            original_url=str(body.url),
            custom_code=body.custom_code,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from None

    return ShortenResponse(
        short_code=result.short_code,
        short_url=f"{settings.base_url}/{result.short_code}",
        original_url=result.original_url,
    )


@router.get("/{short_code}")
def redirect(
    short_code: str,
    request: Request,
    uc: ResolveURLUseCase = Depends(get_resolve_url_uc),
) -> RedirectResponse:
    ip = (
        request.headers.get("x-forwarded-for", request.client.host)
        if request.client
        else "unknown"
    )
    user_agent = request.headers.get("user-agent", "")
    referer = request.headers.get("referer")

    try:
        original_url = uc.execute(
            short_code=short_code,
            ip_address=ip,
            user_agent=user_agent,
            referer=referer,
        )
    except ValueError:
        raise HTTPException(status_code=404, detail="Short URL not found") from None

    return RedirectResponse(url=original_url, status_code=302)


@router.get("/api/{short_code}/stats", response_model=URLStatsResponse)
def get_stats(
    short_code: str,
    uc: GetURLStatsUseCase = Depends(get_url_stats_uc),
) -> URLStatsResponse:
    try:
        return uc.execute(short_code=short_code)
    except ValueError:
        raise HTTPException(status_code=404, detail="Short URL not found") from None
