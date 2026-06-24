"""
用户功能使用记录模型。

这一张表专门负责记录：
1. 用户调用了哪个 AI 功能
2. 调用是否成功、失败或被额度拦截
3. 这次调用的大致输入和输出摘要

这样做的好处是：
1. 不破坏现有用户表结构，兼容已经跑起来的本地数据库
2. 后续做套餐、账单、后台统计时可以直接复用
"""

from datetime import UTC, datetime

from app.extensions import db


class UsageRecord(db.Model):
    """
    用户功能使用记录表。
    """

    __tablename__ = "usage_records"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    feature_key = db.Column(db.String(50), nullable=False, index=True)
    feature_name = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="success", index=True)
    request_summary = db.Column(db.String(255), nullable=False, default="")
    result_summary = db.Column(db.String(255), nullable=False, default="")
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(UTC), index=True)

    def to_dict(self) -> dict:
        """
        输出给接口和页面使用的安全字段。
        """

        return {
            "id": self.id,
            "feature_key": self.feature_key,
            "feature_name": self.feature_name,
            "status": self.status,
            "status_label": {
                "success": "成功",
                "blocked": "已拦截",
                "failed": "失败",
            }.get(self.status, self.status),
            "request_summary": self.request_summary,
            "result_summary": self.result_summary,
            "created_at": self.created_at.isoformat(),
        }
