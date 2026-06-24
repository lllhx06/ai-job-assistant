"""
用户模型定义。

第二步先只放最小必要字段：
1. 邮箱：作为当前版本的唯一登录标识
2. 密码哈希：绝不保存明文密码
3. 昵称：用于页面展示
"""

from datetime import UTC, datetime

from app.extensions import db


class User(db.Model):
    """
    用户数据表。
    """

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    nickname = db.Column(db.String(50), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(UTC))
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
    )

    def to_dict(self) -> dict:
        """
        输出给接口使用的安全字段。
        """

        return {
            "id": self.id,
            "email": self.email,
            "nickname": self.nickname,
            "created_at": self.created_at.isoformat(),
        }
