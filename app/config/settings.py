"""
应用配置定义。

为什么要拆成配置类：
1. 让不同环境的参数边界更清晰。
2. 以后接入数据库、缓存、对象存储时更方便扩展。
"""

import os
from pathlib import Path

from dotenv import load_dotenv


# 在项目根目录查找 .env 文件，便于本地开发直接读取配置。
BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")


def str_to_bool(value: str | None, default: bool = False) -> bool:
    """
    将字符串配置安全转换为布尔值。
    """

    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def normalize_database_url(database_url: str | None) -> str:
    """
    统一兼容不同平台提供的数据库连接串格式。

    说明：
    1. Render / Railway 等平台有时会提供 `postgres://`。
    2. SQLAlchemy 需要使用 `postgresql://` 前缀。
    3. 如果未提供数据库地址，则回退到本地 SQLite。
    """

    if not database_url:
        return f"sqlite:///{BASE_DIR / 'storage' / 'app.db'}"

    normalized = database_url.strip()
    if normalized.startswith("postgres://"):
        normalized = normalized.replace("postgres://", "postgresql://", 1)
    return normalized


class BaseConfig:
    """
    所有环境共用的基础配置。
    """

    APP_NAME = os.getenv("APP_NAME", "AI求职助手")
    APP_ENV = os.getenv("APP_ENV", "development")
    SECRET_KEY = os.getenv("SECRET_KEY", "please-change-this-secret-key")
    HOST = os.getenv("HOST", "127.0.0.1")
    PORT = int(os.getenv("PORT", "5000"))
    DEBUG = str_to_bool(os.getenv("DEBUG"), default=False)

    # 预留后续模块使用的配置项。
    SQLALCHEMY_DATABASE_URI = normalize_database_url(os.getenv("DATABASE_URL"))
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    REDIS_URL = os.getenv("REDIS_URL", "")
    MAX_CONTENT_LENGTH = int(os.getenv("MAX_CONTENT_LENGTH_MB", "10")) * 1024 * 1024
    UPLOAD_ROOT = os.getenv("UPLOAD_ROOT") or str(BASE_DIR / "storage" / "uploads")
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = str_to_bool(os.getenv("SESSION_COOKIE_SECURE"), default=False)
    AI_PROVIDER = os.getenv("AI_PROVIDER", "deepseek")
    DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
    DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
    DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-v4-flash")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    MOCK_INTERVIEW_MAX_ROUNDS = int(os.getenv("MOCK_INTERVIEW_MAX_ROUNDS", "3"))
    FREE_PLAN_DAILY_LIMIT = int(os.getenv("FREE_PLAN_DAILY_LIMIT", "10"))
    ADMIN_EMAILS = [item.strip().lower() for item in os.getenv("ADMIN_EMAILS", "").split(",") if item.strip()]
    QUOTA_LIMIT_ENABLED = str_to_bool(os.getenv("QUOTA_LIMIT_ENABLED"), default=True)


class DevelopmentConfig(BaseConfig):
    """
    开发环境配置。
    """

    APP_ENV = "development"
    DEBUG = True
    QUOTA_LIMIT_ENABLED = str_to_bool(os.getenv("QUOTA_LIMIT_ENABLED"), default=False)
    SESSION_COOKIE_SECURE = str_to_bool(os.getenv("SESSION_COOKIE_SECURE"), default=False)


class TestingConfig(BaseConfig):
    """
    测试环境配置。
    """

    APP_ENV = "testing"
    TESTING = True
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    QUOTA_LIMIT_ENABLED = True
    SESSION_COOKIE_SECURE = False


class ProductionConfig(BaseConfig):
    """
    生产环境配置。
    """

    APP_ENV = "production"
    DEBUG = False
    QUOTA_LIMIT_ENABLED = str_to_bool(os.getenv("QUOTA_LIMIT_ENABLED"), default=True)
    SESSION_COOKIE_SECURE = str_to_bool(os.getenv("SESSION_COOKIE_SECURE"), default=True)
