"""
后台管理服务。

Lite 版后台先聚焦三件最有运营价值的事：
1. 看用户列表
2. 看功能调用统计
3. 看最近任务日志
"""

from app.repositories.usage_record_repository import UsageRecordRepository
from app.repositories.user_repository import UserRepository


class AdminService:
    """
    后台管理核心服务。
    """

    @staticmethod
    def build_dashboard_payload() -> dict:
        """
        汇总后台看板数据。
        """

        users = UserRepository.list_recent(limit=12)
        recent_records = UsageRecordRepository.list_recent_all(limit=18)
        feature_totals = UsageRecordRepository.count_by_feature_all()

        return {
            "summary": {
                "total_users": UserRepository.count_all(),
                "total_usage_records": UsageRecordRepository.count_all(),
                "total_success_calls": UsageRecordRepository.count_success_all(),
                "total_blocked_calls": UsageRecordRepository.count_blocked_all(),
            },
            "feature_totals": feature_totals,
            "users": [user.to_dict() for user in users],
            "recent_records": [record.to_dict() for record in recent_records],
        }
