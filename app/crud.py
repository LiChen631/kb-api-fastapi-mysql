from __future__ import annotations

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models import Asset
from app.schemas import AssetCreate, AssetUpdate


def create(session: Session, payload: AssetCreate) -> Asset:
    asset = Asset(**payload.model_dump())
    session.add(asset)
    session.commit()
    session.refresh(asset)
    return asset


def get(session: Session, asset_id: int) -> Asset | None:
    return session.get(Asset, asset_id)


def list_assets(
    session: Session,
    *,
    category: str | None = None,
    q: str | None = None,
    limit: int = 20,
    offset: int = 0,
) -> tuple[int, list[Asset]]:
    """分页查询，支持分类过滤与关键词匹配（名称/摘要/标签）。"""
    stmt = select(Asset)
    count_stmt = select(func.count()).select_from(Asset)

    if category:
        stmt = stmt.where(Asset.category == category)
        count_stmt = count_stmt.where(Asset.category == category)

    if q:
        like = f"%{q}%"
        cond = or_(Asset.name.like(like), Asset.summary.like(like), Asset.tags.like(like))
        stmt = stmt.where(cond)
        count_stmt = count_stmt.where(cond)

    total = session.scalar(count_stmt) or 0
    rows = session.scalars(stmt.order_by(Asset.updated_at.desc(), Asset.id.desc()).limit(limit).offset(offset)).all()
    return total, list(rows)


def update(session: Session, asset: Asset, payload: AssetUpdate) -> Asset:
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(asset, key, value)
    session.commit()
    session.refresh(asset)
    return asset


def delete(session: Session, asset: Asset) -> None:
    session.delete(asset)
    session.commit()
