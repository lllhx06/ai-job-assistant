"""
使用记录与额度控制服务。

这一层统一负责：
1. 免费版每日额度判断
2. 成功/拦截记录落库
3. 工作台所需的数据汇总
"""

from typing import Any

from flask import current_app

from app.repositories.usage_record_repository import UsageRecordRepository
from app.utils.auth import is_admin_user


class UsageService:
    """
    使用记录与额度控制核心服务。
    """

    FEATURE_DEFINITIONS = {
        "jd_analysis": "岗位 JD 分析",
        "intro_generation": "自我介绍生成",
        "interview_questions": "面试题生成",
        "resume_optimization": "简历优化",
        "mock_interview": "模拟面试",
    }

    @staticmethod
    def check_quota(user_id: int, feature_key: str, current_user=None) -> tuple[bool, dict[str, Any]]:
        """
        检查当前用户是否还有可用额度。
        """

        daily_limit = int(current_app.config["FREE_PLAN_DAILY_LIMIT"])
        used_today = UsageRecordRepository.count_success_today(user_id)
        remaining_today = max(daily_limit - used_today, 0)
        quota_enabled = bool(current_app.config.get("QUOTA_LIMIT_ENABLED", True))
        is_admin = is_admin_user(current_user)

        if not quota_enabled or is_admin:
            return True, {
                "today_limit": daily_limit,
                "used_today": used_today,
                "remaining_today": remaining_today,
                "quota_enabled": quota_enabled,
                "quota_bypassed": True,
                "bypass_reason": "admin" if is_admin else "development",
            }

        if remaining_today <= 0:
            UsageService.record_usage(
                user_id=user_id,
                feature_key=feature_key,
                status="blocked",
                request_summary="今日免费额度已用完",
                result_summary="本次请求被免费额度规则拦截",
            )
            return False, {
                "today_limit": daily_limit,
                "used_today": used_today,
                "remaining_today": remaining_today,
                "quota_enabled": quota_enabled,
                "quota_bypassed": False,
            }

        return True, {
            "today_limit": daily_limit,
            "used_today": used_today,
            "remaining_today": remaining_today,
            "quota_enabled": quota_enabled,
            "quota_bypassed": False,
        }

    @staticmethod
    def record_usage(
        user_id: int,
        feature_key: str,
        status: str = "success",
        request_summary: str = "",
        result_summary: str = "",
    ):
        """
        记录一条功能使用日志。
        """

        feature_name = UsageService.FEATURE_DEFINITIONS.get(feature_key, feature_key)
        return UsageRecordRepository.create(
            user_id=user_id,
            feature_key=feature_key,
            feature_name=feature_name,
            status=status,
            request_summary=UsageService._truncate(request_summary, 255),
            result_summary=UsageService._truncate(result_summary, 255),
        )

    @staticmethod
    def build_dashboard_summary(user_id: int) -> dict[str, Any]:
        """
        汇总工作台展示所需的额度和历史信息。
        """

        daily_limit = int(current_app.config["FREE_PLAN_DAILY_LIMIT"])
        used_today = UsageRecordRepository.count_success_today(user_id)
        remaining_today = max(daily_limit - used_today, 0)
        recent_records = UsageRecordRepository.list_recent(user_id=user_id, limit=8)
        today_feature_counts = UsageRecordRepository.count_by_feature_today(user_id)

        return {
            "today_limit": daily_limit,
            "used_today": used_today,
            "remaining_today": remaining_today,
            "quota_enabled": bool(current_app.config.get("QUOTA_LIMIT_ENABLED", True)),
            "today_feature_counts": today_feature_counts,
            "recent_records": [record.to_dict() for record in recent_records],
        }

    @staticmethod
    def list_history(user_id: int, limit: int = 20) -> list[dict[str, Any]]:
        """
        获取历史记录列表。
        """

        records = UsageRecordRepository.list_recent(user_id=user_id, limit=limit)
        return [record.to_dict() for record in records]

    @staticmethod
    def _truncate(text: str, max_length: int) -> str:
        """
        安全截断展示摘要，避免把长文本整段写入历史。
        """

        normalized = (text or "").replace("\n", " ").strip()
        if len(normalized) <= max_length:
            return normalized
        return f"{normalized[: max_length - 3]}..."
