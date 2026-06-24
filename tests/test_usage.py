"""
历史记录与额度控制测试。
"""

from app import create_app


def create_test_client(free_limit: int = 10):
    """
    创建测试客户端。
    """

    app = create_app("testing")
    app.config["TESTING"] = True
    app.config["FREE_PLAN_DAILY_LIMIT"] = free_limit
    app.config["QUOTA_LIMIT_ENABLED"] = True
    return app.test_client()


def register_and_login(client):
    """
    注册并登录测试用户。
    """

    client.post(
        "/api/v1/auth/register",
        json={
            "email": "usagetester@example.com",
            "nickname": "额度测试用户",
            "password": "123456",
        },
    )


def test_usage_summary_should_require_login():
    """
    未登录获取额度摘要应返回 401。
    """

    client = create_test_client()
    response = client.get("/api/v1/user/usage-summary")
    payload = response.get_json()

    assert response.status_code == 401
    assert payload["message"] == "请先登录"


def test_usage_history_should_record_success_calls():
    """
    成功调用 AI 功能后，应能在历史记录里看到对应记录。
    """

    client = create_test_client()
    register_and_login(client)

    jd_response = client.post(
        "/api/v1/jd/analyze",
        json={
            "jd_text": """
            岗位职责：参与 Python Web 后端开发，熟悉 Flask、MySQL、Redis，
            具备良好的项目经验与沟通能力，能够参与接口开发和问题排查。
            """,
        },
    )
    assert jd_response.status_code == 200

    history_response = client.get("/api/v1/user/history")
    payload = history_response.get_json()

    assert history_response.status_code == 200
    assert payload["code"] == 0
    assert len(payload["data"]["records"]) >= 1
    assert payload["data"]["records"][0]["feature_key"] == "jd_analysis"


def test_usage_summary_should_return_remaining_quota():
    """
    调用功能后，额度摘要应正确变化。
    """

    client = create_test_client(free_limit=3)
    register_and_login(client)

    client.post(
        "/api/v1/intro/generate",
        json={
            "major": "计算机科学与技术",
            "education": "本科应届毕业生",
            "project_experience": "做过一个 Flask 项目，负责接口开发和数据库设计。",
            "target_role": "Python 后端开发实习生",
        },
    )

    response = client.get("/api/v1/user/usage-summary")
    payload = response.get_json()

    assert response.status_code == 200
    assert payload["data"]["today_limit"] == 3
    assert payload["data"]["used_today"] == 1
    assert payload["data"]["remaining_today"] == 2


def test_quota_should_block_when_daily_limit_is_exhausted():
    """
    免费额度用完后，应返回 403 并给出提示。
    """

    client = create_test_client(free_limit=1)
    register_and_login(client)

    first_response = client.post(
        "/api/v1/interview/questions",
        json={"role_name": "Python 后端开发实习生"},
    )
    assert first_response.status_code == 200

    second_response = client.post(
        "/api/v1/jd/analyze",
        json={
            "jd_text": """
            岗位职责：参与 Python Web 后端开发，熟悉 Flask、MySQL、Redis，
            具备良好的项目经验与沟通能力，能够参与接口开发和问题排查。
            """,
        },
    )
    payload = second_response.get_json()

    assert second_response.status_code == 403
    assert payload["message"] == "今日免费额度已用完，请明天再试或升级套餐"
    assert payload["data"]["today_limit"] == 1
    assert payload["data"]["remaining_today"] == 0


def test_quota_should_be_bypassed_when_limit_is_disabled():
    """
    当关闭额度限制时，即使超过免费次数也应允许继续使用。
    """

    app = create_app("testing")
    app.config["TESTING"] = True
    app.config["FREE_PLAN_DAILY_LIMIT"] = 1
    app.config["QUOTA_LIMIT_ENABLED"] = False
    client = app.test_client()
    register_and_login(client)

    first_response = client.post(
        "/api/v1/interview/questions",
        json={"role_name": "Python 后端开发实习生"},
    )
    second_response = client.post(
        "/api/v1/jd/analyze",
        json={
            "jd_text": """
            岗位职责：参与 Python Web 后端开发，熟悉 Flask、MySQL、Redis，
            具备良好的项目经验与沟通能力，能够参与接口开发和问题排查。
            """,
        },
    )
    summary_response = client.get("/api/v1/user/usage-summary")
    summary_payload = summary_response.get_json()

    assert first_response.status_code == 200
    assert second_response.status_code == 200
    assert summary_response.status_code == 200
    assert summary_payload["data"]["quota_enabled"] is False
