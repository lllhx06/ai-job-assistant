"""
模拟面试会话模型。

当前版本先把一场模拟面试需要的最小信息落到数据库里：
1. 归属用户是谁
2. 目标岗位和可选 JD 是什么
3. 当前进行了几轮
4. 对话历史和最终报告分别是什么
5. 当前会话是否已结束
"""

import json
from datetime import UTC, datetime
from typing import Any

from app.extensions import db


class MockInterviewSession(db.Model):
    """
    模拟面试会话表。
    """

    __tablename__ = "mock_interview_sessions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    role_name = db.Column(db.String(120), nullable=False)
    jd_text = db.Column(db.Text, nullable=False, default="")
    status = db.Column(db.String(20), nullable=False, default="in_progress", index=True)
    current_round = db.Column(db.Integer, nullable=False, default=1)
    max_rounds = db.Column(db.Integer, nullable=False, default=3)
    conversation_json = db.Column(db.Text, nullable=False, default="[]")
    report_json = db.Column(db.Text, nullable=False, default="{}")
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(UTC))
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
    )

    def get_conversation(self) -> list[dict[str, Any]]:
        """
        读取会话历史。
        """

        try:
            data = json.loads(self.conversation_json or "[]")
        except json.JSONDecodeError:
            return []

        return data if isinstance(data, list) else []

    def set_conversation(self, messages: list[dict[str, Any]]) -> None:
        """
        保存会话历史。
        """

        self.conversation_json = json.dumps(messages, ensure_ascii=False)

    def get_report(self) -> dict[str, Any]:
        """
        读取最终报告。
        """

        try:
            data = json.loads(self.report_json or "{}")
        except json.JSONDecodeError:
            return {}

        return data if isinstance(data, dict) else {}

    def set_report(self, report: dict[str, Any]) -> None:
        """
        保存最终报告。
        """

        self.report_json = json.dumps(report, ensure_ascii=False)

