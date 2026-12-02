from __future__ import annotations

import os
from functools import lru_cache


class Settings:
    """运行时配置，全部来自环境变量，默认值只用于本地开发。"""

    def __init__(self) -> None:
        self.database_url: str = os.getenv(
            "DATABASE_URL",
            "mysql+pymysql://root:devpass@127.0.0.1:3307/jobagent?charset=utf8mb4",
        )
        self.echo_sql: bool = os.getenv("ECHO_SQL", "0") == "1"
        self.page_size_max: int = int(os.getenv("PAGE_SIZE_MAX", "100"))


@lru_cache
def get_settings() -> Settings:
    return Settings()
