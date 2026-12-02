from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app import crud
from app.config import get_settings
from app.db import get_session
from app.schemas import AssetCreate, AssetOut, AssetUpdate, Page

router = APIRouter(prefix="/assets", tags=["assets"])
settings = get_settings()


@router.post("", response_model=AssetOut, status_code=status.HTTP_201_CREATED)
def create_asset(payload: AssetCreate, session: Session = Depends(get_session)) -> AssetOut:
    return crud.create(session, payload)


@router.get("", response_model=Page)
def list_assets(
    category: str | None = Query(default=None, max_length=50),
    q: str | None = Query(default=None, max_length=100),
    limit: int = Query(default=20, ge=1, le=settings.page_size_max),
    offset: int = Query(default=0, ge=0),
    session: Session = Depends(get_session),
) -> Page:
    total, rows = crud.list_assets(session, category=category, q=q, limit=limit, offset=offset)
    return Page(total=total, limit=limit, offset=offset, items=[AssetOut.model_validate(r) for r in rows])


@router.get("/{asset_id}", response_model=AssetOut)
def get_asset(asset_id: int, session: Session = Depends(get_session)) -> AssetOut:
    asset = crud.get(session, asset_id)
    if asset is None:
        raise HTTPException(status_code=404, detail="asset not found")
    return AssetOut.model_validate(asset)


@router.patch("/{asset_id}", response_model=AssetOut)
def update_asset(
    asset_id: int, payload: AssetUpdate, session: Session = Depends(get_session)
) -> AssetOut:
    asset = crud.get(session, asset_id)
    if asset is None:
        raise HTTPException(status_code=404, detail="asset not found")
    return AssetOut.model_validate(crud.update(session, asset, payload))


@router.delete("/{asset_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_asset(asset_id: int, session: Session = Depends(get_session)) -> None:
    asset = crud.get(session, asset_id)
    if asset is None:
        raise HTTPException(status_code=404, detail="asset not found")
    crud.delete(session, asset)
