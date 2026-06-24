"""
模拟面试仓储层。

这一层负责屏蔽数据库读写细节，
让服务层专注在“面试流程怎么走”，而不是“数据怎么存”。
"""

from app.extensions import db
from app.models.mock_interview_session import MockInterviewSession


class MockInterviewSessionRepository:
    """
    模拟面试会话数据访问封装。
    """

    @staticmethod
    def create(user_id: int, role_name: str, jd_text: str, max_rounds: int) -> MockInterviewSession:
        """
        创建一场新的模拟面试会话。
        """

        session = MockInterviewSession(
            user_id=user_id,
            role_name=role_name,
            jd_text=jd_text,
            max_rounds=max_rounds,
        )
        db.session.add(session)
        db.session.commit()
        return session

    @staticmethod
    def get_by_id(session_id: int) -> MockInterviewSession | None:
        """
        根据主键查询面试会话。
        """

        return db.session.get(MockInterviewSession, session_id)

    @staticmethod
    def save(session: MockInterviewSession) -> MockInterviewSession:
        """
        保存面试会话变更。
        """

        db.session.add(session)
        db.session.commit()
        return session

