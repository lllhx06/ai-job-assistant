"""
第一阶段基础测试。

当前测试目标非常明确：
1. 确认首页可以正常访问。
2. 确认健康检查接口返回统一结构。
"""

from app import create_app


def create_test_client():
    """
    创建测试客户端。
    """

    app = create_app("testing")
    app.config["TESTING"] = True
    return app.test_client()


def test_home_page_should_return_success():
    """
    首页应该返回 200。
    """

    client = create_test_client()
    response = client.get("/")

    assert response.status_code == 200
    assert "AI求职助手".encode("utf-8") in response.data


def test_health_api_should_return_standard_json():
    """
    健康检查接口应该返回统一 JSON 结构。
    """

    client = create_test_client()
    response = client.get("/api/v1/system/health")
    payload = response.get_json()

    assert response.status_code == 200
    assert payload["code"] == 0
    assert payload["message"] == "服务运行正常"
    assert payload["data"]["status"] == "ok"
    assert payload["data"]["environment"] == "testing"
