from __future__ import annotations

import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

os.environ.setdefault(
    "DATABASE_URL",
    "mysql+pymysql://root:devpass@127.0.0.1:3307/jobagent?charset=utf8mb4",
)

from app.db import Base, engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def _require_mysql() -> None:
    """没有 MySQL 时直接跳过，避免用 SQLite 冒充 MySQL 测试。"""
    try:
        with engine.connect() as conn:
            version = conn.execute(text("SELECT VERSION()")).scalar()
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"MySQL 不可用：{exc}")
    assert "8.4" in str(version) or str(version).startswith("8")


@pytest.fixture()
def client() -> TestClient:
    with TestClient(app) as c:
        yield c


@pytest.fixture(autouse=True)
def _clean() -> None:
    # 清理动作可能早于应用 lifespan 建表，这里先确保表存在
    Base.metadata.create_all(bind=engine)
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM assets"))


def test_health(client: TestClient) -> None:
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["database"] == "mysql"


def test_create_and_get(client: TestClient) -> None:
    r = client.post("/assets", json={
        "name": "FastAPI", "category": "framework", "summary": "高性能 Python Web 框架",
        "tags": "python,web", "install_status": "installed", "verify_status": "verified",
    })
    assert r.status_code == 201
    asset = r.json()
    assert asset["id"] > 0

    r2 = client.get(f"/assets/{asset['id']}")
    assert r2.status_code == 200
    assert r2.json()["name"] == "FastAPI"


def test_list_filter_and_search(client: TestClient) -> None:
    for item in [
        {"name": "MySQL", "category": "database", "summary": "关系型数据库", "tags": "sql,db"},
        {"name": "Redis", "category": "database", "summary": "内存缓存", "tags": "cache"},
        {"name": "Docker", "category": "tool", "summary": "容器运行时", "tags": "container"},
    ]:
        assert client.post("/assets", json=item).status_code == 201

    r = client.get("/assets", params={"category": "database"})
    assert r.json()["total"] == 2

    r2 = client.get("/assets", params={"q": "缓存"})
    assert r2.json()["total"] == 1
    assert r2.json()["items"][0]["name"] == "Redis"


def test_pagination(client: TestClient) -> None:
    for i in range(5):
        client.post("/assets", json={"name": f"item{i}", "category": "test", "summary": ""})
    first = client.get("/assets", params={"limit": 2, "offset": 0}).json()
    second = client.get("/assets", params={"limit": 2, "offset": 2}).json()
    assert first["total"] == 5 and len(first["items"]) == 2
    assert {i["id"] for i in first["items"]}.isdisjoint({i["id"] for i in second["items"]})


def test_update_and_delete(client: TestClient) -> None:
    created = client.post("/assets", json={"name": "tmp", "category": "test", "summary": ""}).json()
    aid = created["id"]

    r = client.patch(f"/assets/{aid}", json={"summary": "已更新"})
    assert r.status_code == 200 and r.json()["summary"] == "已更新"

    assert client.delete(f"/assets/{aid}").status_code == 204
    assert client.get(f"/assets/{aid}").status_code == 404


def test_validation(client: TestClient) -> None:
    assert client.post("/assets", json={"name": "", "category": "x"}).status_code == 422
    assert client.get("/assets", params={"limit": 9999}).status_code == 422
