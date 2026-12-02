from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import text

from app.config import get_settings
from app.db import Base, SessionLocal, engine
from app.routers import assets

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 本地开发便利：自动建表。生产应改用 migrations/ 下的 SQL 迁移。
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Knowledge Base API",
    version="1.0.0",
    description="基于 FastAPI + SQLAlchemy + MySQL 的知识资产检索服务",
    lifespan=lifespan,
)

app.include_router(assets.router)


@app.get("/health", tags=["ops"])
def health() -> dict[str, object]:
    """健康检查：确认数据库连通并返回版本。"""
    with SessionLocal() as session:
        version = session.execute(text("SELECT VERSION()")).scalar()
    return {"status": "ok", "database": "mysql", "version": version}
