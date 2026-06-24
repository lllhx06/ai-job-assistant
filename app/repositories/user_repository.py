"""
用户仓储层。

仓储层负责把“怎么查数据库”的细节隔离出去，
这样业务层只需要关心“要什么数据”，不需要关心 SQL/ORM 细节。
"""

from app.extensions import db
from app.models.user import User


class UserRepository:
    """
    用户数据访问封装。
    """

    @staticmethod
    def get_by_email(email: str) -> User | None:
        """
        根据邮箱查询用户。
        """

        return User.query.filter_by(email=email).first()

    @staticmethod
    def get_by_id(user_id: int) -> User | None:
        """
        根据主键查询用户。
        """

        return db.session.get(User, user_id)

    @staticmethod
    def create(email: str, nickname: str, password_hash: str) -> User:
        """
        创建用户。
        """

        user = User(email=email, nickname=nickname, password_hash=password_hash)
        db.session.add(user)
        db.session.commit()
        return user

    @staticmethod
    def list_recent(limit: int = 20) -> list[User]:
        """
        获取最近注册的用户列表。
        """

        return User.query.order_by(User.created_at.desc(), User.id.desc()).limit(limit).all()

    @staticmethod
    def count_all() -> int:
        """
        统计用户总数。
        """

        return User.query.count()
