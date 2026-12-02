-- 知识资产表：FastAPI + MySQL 服务的基础 schema
-- 用 utf8mb4 以支持中文与 emoji

CREATE TABLE IF NOT EXISTS assets (
    id             BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    name           VARCHAR(200)    NOT NULL,
    category       VARCHAR(50)     NOT NULL,
    summary        TEXT            NOT NULL,
    tags           VARCHAR(500)    NOT NULL DEFAULT '',
    install_status VARCHAR(32)     NOT NULL DEFAULT 'unknown',
    verify_status  VARCHAR(32)     NOT NULL DEFAULT 'unknown',
    created_at     DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at     DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY idx_assets_category (category),
    KEY idx_assets_updated (updated_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
