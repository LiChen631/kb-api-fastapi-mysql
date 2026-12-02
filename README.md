# Knowledge Base API · FastAPI + MySQL

基于 **FastAPI + SQLAlchemy 2.x + MySQL 8.4** 的知识资产检索服务。
把日常积累的工具、命令、故障解法沉淀成可检索、可增删改的资产库。

## 技术栈

| 层 | 选型 |
|---|---|
| Web 框架 | FastAPI 0.115+ |
| ORM | SQLAlchemy 2.x（`Mapped` 类型注解） |
| 驱动 | PyMySQL |
| 数据库 | MySQL 8.4（utf8mb4） |
| 校验 | Pydantic v2 |
| 测试 | pytest + FastAPI TestClient（连真实 MySQL） |

## 功能

- `POST /assets` 创建资产
- `GET /assets` 分页列表，支持 `category` 过滤与 `q` 关键词检索
- `GET /assets/{id}` 查询单条
- `PATCH /assets/{id}` 局部更新
- `DELETE /assets/{id}` 删除
- `GET /health` 健康检查（返回真实 MySQL 版本）
- `/docs` 自动生成的交互式 API 文档

## 快速开始

```bash
# 1. 启动 MySQL（也可用本机已装的 MySQL 8.4）
docker compose up -d

# 2. 安装依赖
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt    # Windows
# source .venv/bin/activate && pip install -r requirements.txt   # macOS/Linux

# 3. 配置连接串
copy .env.example .env      # 按需修改 DATABASE_URL

# 4. 建表（二选一）
mysql -h 127.0.0.1 -P 3307 -u root -pdevpass jobagent < migrations/001_init.sql
# 或不执行迁移，应用启动时会自动 create_all

# 5. 运行
.venv\Scripts\python -m uvicorn app.main:app --host 127.0.0.1 --port 8099
```

打开 <http://127.0.0.1:8099/docs> 查看接口文档。

## 测试

```bash
.venv\Scripts\python -m pytest -q
```

测试会连**真实 MySQL**；若数据库不可用则自动 skip，不会用 SQLite 冒充通过。

当前结果：`6 passed`（MySQL 8.4.13）。

## 项目结构

```
app/
├── main.py          FastAPI 应用与 lifespan
├── config.py        环境变量配置
├── db.py            engine / session / Base
├── models.py        SQLAlchemy 模型
├── schemas.py       Pydantic 请求响应模型
├── crud.py          数据访问层
└── routers/
    └── assets.py    资产接口
migrations/
└── 001_init.sql     建表 SQL（utf8mb4 + 索引）
tests/
└── test_api.py      接口测试
docker-compose.yml   本地 MySQL
```

## 设计取舍

- **分页上限可配**：`PAGE_SIZE_MAX` 环境变量，防止一次拉全表。
- **只做局部更新**：`PATCH` 用 `exclude_unset`，未传字段不改动。
- **搜索用 LIKE 起步**：数据量小时足够；上量后应换成 MySQL `FULLTEXT` 或外部检索引擎。
- **测试不允许降级**：连不上 MySQL 就 skip，避免"测试通过但没测真库"。

## License

MIT
