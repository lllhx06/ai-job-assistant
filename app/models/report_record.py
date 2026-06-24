"""
用户历史报告模型。

这张表用于沉淀真正可回看的报告结果，而不是只有调用日志：
1. 哪个用户生成了报告
2. 报告属于哪个功能模块
3. 报告标题是什么
4. 输入摘要和结构化结果分别是什么
"""

import json
from datetime import UTC, datetime
from typing import Any

from app.extensions import db


class ReportRecord(db.Model):
    """
    用户历史报告表。
    """

    __tablename__ = "report_records"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    feature_key = db.Column(db.String(50), nullable=False, index=True)
    feature_name = db.Column(db.String(100), nullable=False)
    title = db.Column(db.String(160), nullable=False)
    input_summary = db.Column(db.Text, nullable=False, default="")
    result_json = db.Column(db.Text, nullable=False, default="{}")
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(UTC), index=True)

    def get_result(self) -> dict[str, Any]:
        """
        读取结构化结果。
        """

        try:
            payload = json.loads(self.result_json or "{}")
        except json.JSONDecodeError:
            return {}

        return payload if isinstance(payload, dict) else {}

    def set_result(self, payload: dict[str, Any]) -> None:
        """
        保存结构化结果。
        """

        self.result_json = json.dumps(payload, ensure_ascii=False)

    def to_dict(self) -> dict[str, Any]:
        """
        输出给接口或页面使用的安全字段。
        """

        return {
            "id": self.id,
            "feature_key": self.feature_key,
            "feature_name": self.feature_name,
            "title": self.title,
            "input_summary": self.input_summary,
            "created_at": self.created_at.isoformat(),
        }
