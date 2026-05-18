from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from src.infrastructure.database import Base


class ShortURLModel(Base):
    __tablename__ = "short_urls"

    id = Column(Integer, primary_key=True, autoincrement=True)
    original_url = Column(Text, nullable=False)
    short_code = Column(String(10), unique=True, nullable=False, index=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    expires_at = Column(DateTime, nullable=True)
    clicks = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)

    click_events = relationship(
        "ClickEventModel", back_populates="short_url", cascade="all, delete-orphan"
    )


class ClickEventModel(Base):
    __tablename__ = "click_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    short_url_id = Column(Integer, ForeignKey("short_urls.id"), nullable=False)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    ip_address = Column(String(45), nullable=False)
    user_agent = Column(Text, nullable=False)
    referer = Column(Text, nullable=True)
    country = Column(String(100), nullable=True)

    short_url = relationship("ShortURLModel", back_populates="click_events")
