"""
面试题生成功能测试。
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
            "email": "questiontester@example.com",
            "nickname": "题目测试用户",
            "password": "123456",
        },
    )


def test_interview_page_should_require_login():
    """
    未登录访问面试题页面应跳转到登录页。
    """

    client = create_test_client()
    response = client.get("/interview/")

    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]


def test_interview_generation_should_require_login():
    """
    未登录调用面试题接口应返回 401。
    """

    client = create_test_client()
    response = client.post("/api/v1/interview/questions", json={"role_name": "Python 后端开发实习生"})
    payload = response.get_json()

    assert response.status_code == 401
    assert payload["message"] == "请先登录"


def test_interview_generation_should_return_structured_result_after_login():
    """
    登录后应返回结构化面试题结果。
    """

    client = create_test_client()
    register_and_login(client)

    response = client.post(
        "/api/v1/interview/questions",
        json={
            "role_name": "Python 后端开发实习生",
            "jd_text": "熟悉 Python、Flask、MySQL、Redis，具备项目实践经验和沟通能力。",
        },
    )
    payload = response.get_json()

    assert response.status_code == 200
    assert payload["code"] == 0
    assert "question_groups" in payload["data"]
    assert "prep_tips" in payload["data"]
    assert "summary" in payload["data"]


def test_interview_generation_should_require_role_name():
    """
    岗位名称为空时应返回校验错误。
    """

    client = create_test_client()
    register_and_login(client)

    response = client.post("/api/v1/interview/questions", json={"role_name": ""})
    payload = response.get_json()

    assert response.status_code == 400
    assert payload["message"] == "请输入岗位名称"
