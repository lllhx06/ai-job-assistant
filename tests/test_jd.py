"""
岗位 JD 分析功能测试。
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
    注册并登录一个测试用户。
    """

    client.post(
        "/api/v1/auth/register",
        json={
            "email": "jdtester@example.com",
            "nickname": "JD测试用户",
            "password": "123456",
        },
    )


def test_jd_page_should_require_login():
    """
    未登录访问 JD 页面应跳转到登录页。
    """

    client = create_test_client()
    response = client.get("/jd/")

    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]


def test_jd_analysis_should_require_login():
    """
    未登录调用 JD 分析接口应返回 401。
    """

    client = create_test_client()
    response = client.post("/api/v1/jd/analyze", json={"jd_text": "Python Flask MySQL Redis 项目经验"})
    payload = response.get_json()

    assert response.status_code == 401
    assert payload["message"] == "请先登录"


def test_jd_analysis_should_return_structured_result_after_login():
    """
    登录后调用 JD 分析接口应返回结构化结果。
    """

    client = create_test_client()
    register_and_login(client)

    response = client.post(
        "/api/v1/jd/analyze",
        json={
            "jd_text": """
            岗位职责：参与 Python Web 后端开发，熟悉 Flask、MySQL、Redis，
            具备良好的项目经验与沟通能力，能够参与接口开发和问题排查。
            """,
        },
    )
    payload = response.get_json()

    assert response.status_code == 200
    assert payload["code"] == 0
    assert "core_skills" in payload["data"]
    assert "interview_focus" in payload["data"]
    assert "learning_path" in payload["data"]
    assert "skill_priority" in payload["data"]


def test_jd_analysis_should_reject_short_input():
    """
    JD 内容过短时应返回校验错误。
    """

    client = create_test_client()
    register_and_login(client)

    response = client.post("/api/v1/jd/analyze", json={"jd_text": "太短了"})
    payload = response.get_json()

    assert response.status_code == 400
    assert payload["message"] == "岗位 JD 内容过短，请至少输入 20 个字符"
