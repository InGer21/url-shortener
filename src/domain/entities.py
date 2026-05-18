from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ShortURL(BaseModel):
    id: int | None = None
    original_url: str
    short_code: str
    created_at: datetime | None = None
    expires_at: datetime | None = None
    clicks: int = 0
    is_active: bool = True

    model_config = ConfigDict(from_attributes=True)


class ClickEvent(BaseModel):
    id: int | None = None
    short_url_id: int
    timestamp: datetime | None = None
    ip_address: str
    user_agent: str
    referer: str | None = None
    country: str | None = None

    model_config = ConfigDict(from_attributes=True)
