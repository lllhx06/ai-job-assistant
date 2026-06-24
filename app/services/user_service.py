"""
用户服务层。
"""

from app.repositories.user_repository import UserRepository
from app.services.usage_service import UsageService


class UserService:
    """
    用户资料查询服务。
    """

    @staticmethod
    def get_profile(user_id: int):
        """
        返回用户资料。
        """

        user = UserRepository.get_by_id(user_id)
        if not user:
            raise ValueError("用户不存在")
        return user

    @staticmethod
    def get_dashboard_payload(user_id: int) -> dict:
        """
        返回工作台页所需的数据。
        """

        user = UserService.get_profile(user_id)
        usage_summary = UsageService.build_dashboard_summary(user_id)
        return {
            "user": user,
            "usage_summary": usage_summary,
        }
