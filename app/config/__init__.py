"""
配置模块统一出口。

这里集中处理“应该加载哪套配置”的逻辑，避免在业务代码里到处判断环境。
"""

import os

from app.config.settings import DevelopmentConfig, ProductionConfig, TestingConfig


CONFIG_MAPPING = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}


def get_config(config_name: str | None = None):
    """
    根据传入参数或环境变量返回对应配置类。
    """

    current_config = config_name or os.getenv("APP_ENV", "development")
    return CONFIG_MAPPING.get(current_config, DevelopmentConfig)
