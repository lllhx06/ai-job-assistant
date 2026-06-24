"""
扩展组件统一管理。

为什么要单独抽出 extensions：
1. 避免数据库对象在不同模块里重复创建。
2. 后续接入迁移、缓存、任务队列时，初始化方式保持一致。
"""

from flask_sqlalchemy import SQLAlchemy


# 关闭对象变更追踪，减少无意义开销。
db = SQLAlchemy(session_options={"expire_on_commit": False})
