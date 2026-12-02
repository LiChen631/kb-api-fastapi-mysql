from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class AssetBase(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    category: str = Field(min_length=1, max_length=50)
    summary: str = Field(default="", max_length=5000)
    tags: str = Field(default="", max_length=500)
    install_status: str = Field(default="unknown", max_length=32)
    verify_status: str = Field(default="unknown", max_length=32)


class AssetCreate(AssetBase):
    pass


class AssetUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    category: str | None = Field(default=None, min_length=1, max_length=50)
    summary: str | None = Field(default=None, max_length=5000)
    tags: str | None = Field(default=None, max_length=500)
    install_status: str | None = Field(default=None, max_length=32)
    verify_status: str | None = Field(default=None, max_length=32)


class AssetOut(AssetBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime


class Page(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[AssetOut]
