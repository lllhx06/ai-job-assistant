"""
使用记录仓储层。

这里集中处理使用记录相关的数据库查询，
避免控制器和服务层直接拼 ORM 细节。
"""

from datetime import UTC, date, datetime, time, timedelta

from app.extensions import db
from app.models.usage_record import UsageRecord


class UsageRecordRepository:
    """
    使用记录数据访问封装。
    """

    @staticmethod
    def create(
        user_id: int,
        feature_key: str,
        feature_name: str,
        status: str,
        request_summary: str = "",
        result_summary: str = "",
    ) -> UsageRecord:
        """
        创建一条使用记录。
        """

        record = UsageRecord(
            user_id=user_id,
            feature_key=feature_key,
            feature_name=feature_name,
            status=status,
            request_summary=request_summary,
            result_summary=result_summary,
        )
        db.session.add(record)
        db.session.commit()
        return record

    @staticmethod
    def count_success_today(user_id: int) -> int:
        """
        统计用户今天成功使用的次数。
        """

        start_time, end_time = UsageRecordRepository._today_range()
        return (
            UsageRecord.query.filter(
                UsageRecord.user_id == user_id,
                UsageRecord.status == "success",
                UsageRecord.created_at >= start_time,
                UsageRecord.created_at < end_time,
            ).count()
        )

    @staticmethod
    def list_recent(user_id: int, limit: int = 10) -> list[UsageRecord]:
        """
        获取最近的使用记录。
        """

        return (
            UsageRecord.query.filter_by(user_id=user_id)
            .order_by(UsageRecord.created_at.desc(), UsageRecord.id.desc())
            .limit(limit)
            .all()
        )

    @staticmethod
    def count_by_feature_today(user_id: int) -> dict[str, int]:
        """
        统计用户今天各功能成功调用次数。
        """

        start_time, end_time = UsageRecordRepository._today_range()
        rows = (
            db.session.query(UsageRecord.feature_key, db.func.count(UsageRecord.id))
            .filter(
                UsageRecord.user_id == user_id,
                UsageRecord.status == "success",
                UsageRecord.created_at >= start_time,
                UsageRecord.created_at < end_time,
            )
            .group_by(UsageRecord.feature_key)
            .all()
        )
        return {feature_key: count for feature_key, count in rows}

    @staticmethod
    def count_all() -> int:
        """
        统计所有使用记录数量。
        """

        return UsageRecord.query.count()

    @staticmethod
    def count_success_all() -> int:
        """
        统计所有成功调用次数。
        """

        return UsageRecord.query.filter_by(status="success").count()

    @staticmethod
    def count_blocked_all() -> int:
        """
        统计所有被拦截次数。
        """

        return UsageRecord.query.filter_by(status="blocked").count()

    @staticmethod
    def list_recent_all(limit: int = 20) -> list[UsageRecord]:
        """
        获取全站最近的使用记录。
        """

        return UsageRecord.query.order_by(UsageRecord.created_at.desc(), UsageRecord.id.desc()).limit(limit).all()

    @staticmethod
    def count_by_feature_all() -> dict[str, int]:
        """
        统计全站各功能调用次数。
        """

        rows = (
            db.session.query(UsageRecord.feature_key, db.func.count(UsageRecord.id))
            .filter(UsageRecord.status == "success")
            .group_by(UsageRecord.feature_key)
            .all()
        )
        return {feature_key: count for feature_key, count in rows}

    @staticmethod
    def _today_range() -> tuple[datetime, datetime]:
        """
        获取今天的起止时间。
        """

        today = date.today()
        start_time = datetime.combine(today, time.min, tzinfo=UTC)
        end_time = start_time + timedelta(days=1)
        return start_time, end_time
