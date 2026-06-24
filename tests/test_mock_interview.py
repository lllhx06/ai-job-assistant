"""
模拟面试功能测试。
"""

from app import create_app


def create_test_client():
    """
    创建测试客户端。
    """

    app = create_app("testing")
    app.config["TESTING"] = True
    return app.test_client()


def register_and_login(client):
    """
    注册并登录测试用户。
    """

    client.post(
        "/api/v1/auth/register",
        json={
            "email": "mocktester@example.com",
            "nickname": "模拟面试用户",
            "password": "123456",
        },
    )


def test_mock_interview_page_should_require_login():
    """
    未登录访问模拟面试页面应跳转到登录页。
    """

    client = create_test_client()
    response = client.get("/mock-interview/")

    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]


def test_mock_interview_start_should_require_login():
    """
    未登录开启模拟面试应返回 401。
    """

    client = create_test_client()
    response = client.post("/api/v1/mock-interview/start", json={"role_name": "Python 后端开发实习生"})
    payload = response.get_json()

    assert response.status_code == 401
    assert payload["message"] == "请先登录"


def test_mock_interview_start_should_return_first_question_after_login():
    """
    登录后开始模拟面试应返回首轮问题。
    """

    client = create_test_client()
    register_and_login(client)

    response = client.post(
        "/api/v1/mock-interview/start",
        json={
            "role_name": "Python 后端开发实习生",
            "jd_text": "熟悉 Python、Flask、MySQL 和 Redis，具备项目实践经验与沟通能力。",
        },
    )
    payload = response.get_json()

    assert response.status_code == 200
    assert payload["code"] == 0
    assert payload["data"]["status"] == "in_progress"
    assert payload["data"]["current_round"] == 1
    assert payload["data"]["session_id"]
    assert payload["data"]["interviewer_message"]


def test_mock_interview_should_complete_and_return_report():
    """
    完成多轮回答后应能拿到最终报告。
    """

    client = create_test_client()
    register_and_login(client)

    start_response = client.post(
        "/api/v1/mock-interview/start",
        json={"role_name": "Python 后端开发实习生"},
    )
    session_id = start_response.get_json()["data"]["session_id"]

    reply_payloads = [
        "我是一名计算机专业应届生，最近重点准备 Python 后端开发方向，做过一个 Flask 校园平台项目，负责登录鉴权、接口开发和数据库设计。",
        "在项目里我主要负责后端接口和 MySQL 表结构设计，遇到过查询慢的问题，我先看 SQL 和索引，再结合日志排查，最后通过补充索引和调整查询方式优化了响应速度。",
        "如果继续复盘，我觉得自己还需要补齐更系统的性能优化和线上问题定位能力，接下来会通过继续做项目和复盘排查案例来加强。",
    ]

    for index, answer_text in enumerate(reply_payloads):
        response = client.post(
            "/api/v1/mock-interview/reply",
            json={
                "session_id": session_id,
                "answer_text": answer_text,
            },
        )
        payload = response.get_json()

        assert response.status_code == 200
        assert payload["code"] == 0

        if index < 2:
            assert payload["data"]["status"] == "in_progress"
            assert payload["data"]["interviewer_message"]
        else:
            assert payload["data"]["status"] == "completed"
            assert payload["data"]["report_ready"] is True

    report_response = client.get(f"/api/v1/mock-interview/report/{session_id}")
    report_payload = report_response.get_json()

    assert report_response.status_code == 200
    assert report_payload["code"] == 0
    assert "professional_score" in report_payload["data"]
    assert "communication_score" in report_payload["data"]
    assert "overall_score" in report_payload["data"]
    assert "suggestions" in report_payload["data"]
