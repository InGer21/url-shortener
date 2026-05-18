from datetime import datetime, timezone

from sqlalchemy.orm import Session

from src.domain.entities import ClickEvent, ShortURL
from src.domain.ports import ClickRepository, URLRepository
from src.infrastructure.db.models import ClickEventModel, ShortURLModel


class SQLURLRepository(URLRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def save(self, url: ShortURL) -> ShortURL:
        if url.id is None:
            model = ShortURLModel(
                original_url=url.original_url,
                short_code=url.short_code,
                created_at=url.created_at or datetime.now(timezone.utc),
                expires_at=url.expires_at,
                clicks=url.clicks,
                is_active=url.is_active,
            )
            self.session.add(model)
            self.session.commit()
            self.session.refresh(model)
            return ShortURL.model_validate(model)

        found = self.session.get(ShortURLModel, url.id)
        if found is None:
            raise ValueError(f"ShortURL with id {url.id} not found")

        for field, value in url.model_dump(exclude_unset=True).items():
            setattr(found, field, value)
        self.session.commit()
        self.session.refresh(found)
        return ShortURL.model_validate(found)

    def get_by_code(self, code: str) -> ShortURL | None:
        model = (
            self.session.query(ShortURLModel)
            .filter(ShortURLModel.short_code == code)
            .first()
        )
        return ShortURL.model_validate(model) if model else None

    def get_by_id(self, id: int) -> ShortURL | None:
        model = self.session.get(ShortURLModel, id)
        return ShortURL.model_validate(model) if model else None

    def exists_by_original_url(self, url: str) -> bool:
        return (
            self.session.query(ShortURLModel)
            .filter(ShortURLModel.original_url == url)
            .first()
            is not None
        )

    def list_all(self) -> list[ShortURL]:
        models = self.session.query(ShortURLModel).all()
        return [ShortURL.model_validate(m) for m in models]

    def increment_clicks(self, code: str) -> None:
        self.session.query(ShortURLModel).filter(
            ShortURLModel.short_code == code
        ).update(
            {ShortURLModel.clicks: ShortURLModel.clicks + 1}
        )
        self.session.commit()


class SQLClickRepository(ClickRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def save(self, click: ClickEvent) -> ClickEvent:
        model = ClickEventModel(
            short_url_id=click.short_url_id,
            timestamp=click.timestamp or datetime.now(timezone.utc),
            ip_address=click.ip_address,
            user_agent=click.user_agent,
            referer=click.referer,
            country=click.country,
        )
        self.session.add(model)
        self.session.commit()
        self.session.refresh(model)
        return ClickEvent.model_validate(model)

    def get_by_short_url(self, short_url_id: int) -> list[ClickEvent]:
        models = (
            self.session.query(ClickEventModel)
            .filter(ClickEventModel.short_url_id == short_url_id)
            .all()
        )
        return [ClickEvent.model_validate(m) for m in models]

    def get_click_count(self, short_url_id: int) -> int:
        return (
            self.session.query(ClickEventModel)
            .filter(ClickEventModel.short_url_id == short_url_id)
            .count()
        )
