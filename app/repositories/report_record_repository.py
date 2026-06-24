"""
报告仓储层。
"""

from datetime import datetime, time

from sqlalchemy import or_

from app.extensions import db
from app.models.report_record import ReportRecord


class ReportRecordRepository:
    """
    报告数据访问封装。
    """

    @staticmethod
    def create(
        user_id: int,
        feature_key: str,
        feature_name: str,
        title: str,
        input_summary: str,
        result_payload: dict,
    ) -> ReportRecord:
        """
        创建一条报告记录。
        """

        report = ReportRecord(
            user_id=user_id,
            feature_key=feature_key,
            feature_name=feature_name,
            title=title,
            input_summary=input_summary,
        )
        report.set_result(result_payload)
        db.session.add(report)
        db.session.commit()
        return report

    @staticmethod
    def get_by_id(report_id: int) -> ReportRecord | None:
        """
        根据主键查询报告。
        """

        return db.session.get(ReportRecord, report_id)

    @staticmethod
    def list_recent_by_user(
        user_id: int,
        limit: int = 20,
        feature_key: str | None = None,
        keyword: str | None = None,
        page: int = 1,
        sort_by: str = "created_desc",
        start_date: str | None = None,
        end_date: str | None = None,
    ) -> tuple[list[ReportRecord], int]:
        """
        获取用户最近的报告列表，并支持搜索与分页。
        """

        query = ReportRecord.query.filter_by(user_id=user_id)
        if feature_key:
            query = query.filter_by(feature_key=feature_key)

        if keyword:
            like_keyword = f"%{keyword}%"
            query = query.filter(
                or_(
                    ReportRecord.title.ilike(like_keyword),
                    ReportRecord.input_summary.ilike(like_keyword),
                    ReportRecord.feature_name.ilike(like_keyword),
                )
            )

        start_datetime = ReportRecordRepository._parse_date(start_date, is_end=False)
        end_datetime = ReportRecordRepository._parse_date(end_date, is_end=True)
        if start_datetime:
            query = query.filter(ReportRecord.created_at >= start_datetime)
        if end_datetime:
            query = query.filter(ReportRecord.created_at <= end_datetime)

        order_mapping = {
            "created_desc": (ReportRecord.created_at.desc(), ReportRecord.id.desc()),
            "created_asc": (ReportRecord.created_at.asc(), ReportRecord.id.asc()),
            "title_asc": (ReportRecord.title.asc(), ReportRecord.id.desc()),
            "title_desc": (ReportRecord.title.desc(), ReportRecord.id.desc()),
        }
        order_by_columns = order_mapping.get(sort_by, order_mapping["created_desc"])

        total = query.count()
        safe_page = max(1, page)
        safe_limit = max(1, limit)
        reports = (
            query.order_by(*order_by_columns)
            .offset((safe_page - 1) * safe_limit)
            .limit(safe_limit)
            .all()
        )
        return reports, total

    @staticmethod
    def delete(report: ReportRecord) -> None:
        """
        删除一条报告记录。
        """

        db.session.delete(report)
        db.session.commit()

    @staticmethod
    def _parse_date(value: str | None, is_end: bool) -> datetime | None:
        """
        将前端传入的日期字符串解析为可用于筛选的时间边界。
        """

        if not value:
            return None

        try:
            parsed_date = datetime.strptime(value, "%Y-%m-%d").date()
        except ValueError:
            return None

        target_time = time.max if is_end else time.min
        return datetime.combine(parsed_date, target_time)
