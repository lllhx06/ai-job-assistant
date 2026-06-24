"""
历史报告与导出功能测试。
"""

from datetime import UTC, datetime, timedelta
from io import BytesIO

from pypdf import PdfReader

from app import create_app
from app.extensions import db
from app.models.report_record import ReportRecord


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
            "email": "reporttester@example.com",
            "nickname": "报告测试用户",
            "password": "123456",
        },
    )


def register_and_login_with_identity(client, email: str, nickname: str):
    """
    使用指定身份注册并登录，避免测试之间互相污染额度。
    """

    client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "nickname": nickname,
            "password": "123456",
        },
    )


def test_report_page_should_require_login():
    """
    未登录访问历史报告页面应跳转到登录页。
    """

    client = create_test_client()
    response = client.get("/reports/")

    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]


def test_report_detail_page_should_require_login():
    """
    未登录访问历史报告详情页应跳转到登录页。
    """

    client = create_test_client()
    response = client.get("/reports/1")

    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]


def test_report_list_should_contain_generated_jd_report():
    """
    生成 JD 分析后，应能在报告列表里看到报告。
    """

    client = create_test_client()
    register_and_login(client)

    analysis_response = client.post(
        "/api/v1/jd/analyze",
        json={
            "jd_text": """
            岗位职责：参与 Python Web 后端开发，熟悉 Flask、MySQL、Redis，
            具备良好的项目经验与沟通能力，能够参与接口开发和问题排查。
            """,
        },
    )
    payload = analysis_response.get_json()

    assert analysis_response.status_code == 200
    assert "report_id" in payload["data"]

    list_response = client.get("/api/v1/reports/")
    list_payload = list_response.get_json()

    assert list_response.status_code == 200
    assert len(list_payload["data"]["reports"]) >= 1
    assert list_payload["data"]["reports"][0]["feature_key"] == "jd_analysis"


def test_report_detail_and_export_should_work():
    """
    报告详情接口和导出接口应可正常工作。
    """

    client = create_test_client()
    register_and_login(client)

    intro_response = client.post(
        "/api/v1/intro/generate",
        json={
            "target_role": "Python 后端开发实习生",
            "major": "计算机科学与技术",
            "education": "本科应届毕业生",
            "project_experience": "独立完成一个基于 Flask 的校园二手交易平台，负责后端接口开发、MySQL 数据库设计和登录鉴权模块。",
        },
    )
    report_id = intro_response.get_json()["data"]["report_id"]

    detail_response = client.get(f"/api/v1/reports/{report_id}")
    detail_payload = detail_response.get_json()

    assert detail_response.status_code == 200
    assert detail_payload["data"]["id"] == report_id
    assert "result" in detail_payload["data"]

    export_response = client.get(f"/api/v1/reports/{report_id}/export")

    assert export_response.status_code == 200
    assert "text/plain" in export_response.headers["Content-Type"]
    assert "AI 求职助手报告".encode("utf-8") in export_response.data
    assert "30 秒版本".encode("utf-8") in export_response.data
    assert "表达提示".encode("utf-8") in export_response.data
    assert "功能模块".encode("utf-8") not in export_response.data
    assert "生成时间：20".encode("utf-8") in export_response.data
    assert "+00:00".encode("utf-8") not in export_response.data
    assert "meta".encode("utf-8") not in export_response.data
    assert "deepseek".encode("utf-8") not in export_response.data

    pdf_export_response = client.get(f"/api/v1/reports/{report_id}/export/pdf")

    assert pdf_export_response.status_code == 200
    assert "application/pdf" in pdf_export_response.headers["Content-Type"]
    assert pdf_export_response.data.startswith(b"%PDF")
    assert len(pdf_export_response.data) > 1000

    pdf_text = "\n".join(page.extract_text() or "" for page in PdfReader(BytesIO(pdf_export_response.data)).pages)
    assert "AI 求职助手" in pdf_text
    assert "正式报告" in pdf_text
    assert "功能模块" not in pdf_text


def test_report_detail_page_should_render_structured_content():
    """
    已登录用户应能打开历史报告详情页，并看到结构化展示内容。
    """

    client = create_test_client()
    register_and_login_with_identity(client, email="reportdetail@example.com", nickname="详情页测试用户")

    analysis_response = client.post(
        "/api/v1/jd/analyze",
        json={
            "jd_text": (
                "岗位职责：参与 Python Web 后端开发，熟悉 Flask、MySQL、Redis，"
                "具备接口联调、问题排查和跨团队沟通能力。"
            ),
        },
    )
    report_id = analysis_response.get_json()["data"]["report_id"]

    detail_page_response = client.get(f"/reports/{report_id}")

    assert detail_page_response.status_code == 200
    page_text = detail_page_response.get_data(as_text=True)
    assert "历史报告详情" in page_text
    assert "这份结果已经整理成正式复盘页" in page_text
    assert "核心技能" in page_text
    assert "查看详情接口" not in page_text


def test_pdf_export_should_keep_long_input_summary_visible():
    """
    当输入摘要较长时，PDF 导出仍应包含完整摘要文本。
    """

    client = create_test_client()
    register_and_login(client)

    long_jd_text = (
        "岗位职责包括参与后端接口开发、数据库设计、接口联调、线上问题排查、"
        "日志分析、性能优化、业务需求拆解、跨团队沟通协作，同时要求具备较强的学习能力、"
        "项目 ownership 和稳定交付意识。"
    )

    analysis_response = client.post(
        "/api/v1/jd/analyze",
        json={
            "jd_text": long_jd_text,
        },
    )
    report_id = analysis_response.get_json()["data"]["report_id"]

    pdf_export_response = client.get(f"/api/v1/reports/{report_id}/export/pdf")

    assert pdf_export_response.status_code == 200

    pdf_text = "\n".join(page.extract_text() or "" for page in PdfReader(BytesIO(pdf_export_response.data)).pages)
    assert "输入摘要" in pdf_text
    assert "线上问题排查" in pdf_text
    assert "跨团队沟通协作" in pdf_text
    assert "功能模块" not in pdf_text


def test_jd_report_should_store_full_input_summary_for_export():
    """
    岗位 JD 分析报告应保存完整输入摘要，而不是只截断前一小段。
    """

    client = create_test_client()
    register_and_login(client)

    long_jd_text = (
        "岗位名称：Python 后端开发实习生。"
        "岗位职责：1. 参与 Web 后端接口开发与维护；2. 协助完成 MySQL 数据库设计与接口联调；"
        "3. 参与业务需求分析、问题排查与性能优化。"
        "任职要求：1. 熟悉 Python 语言，了解 Flask 或 Django；"
        "2. 掌握 MySQL、Redis 等基础数据库与缓存知识；"
        "3. 具备良好的沟通能力、学习能力和项目实践经验；"
        "4. 有实际项目、实习经历者优先。"
    )

    analysis_response = client.post(
        "/api/v1/jd/analyze",
        json={"jd_text": long_jd_text},
    )
    report_id = analysis_response.get_json()["data"]["report_id"]

    detail_response = client.get(f"/api/v1/reports/{report_id}")
    detail_payload = detail_response.get_json()

    assert detail_response.status_code == 200
    assert detail_payload["data"]["input_summary"] == long_jd_text

    pdf_export_response = client.get(f"/api/v1/reports/{report_id}/export/pdf")
    pdf_text = "\n".join(page.extract_text() or "" for page in PdfReader(BytesIO(pdf_export_response.data)).pages)

    assert "岗位职责：1. 参与 Web 后端接口开发与维护" in pdf_text
    assert "掌握 MySQL、Redis 等基础数据库与缓存知识" in pdf_text


def test_report_list_should_support_feature_filter_and_continue_url():
    """
    历史报告列表应支持按功能筛选，详情里应返回继续使用链接。
    """

    client = create_test_client()
    register_and_login_with_identity(client, email="reportfilter@example.com", nickname="筛选测试用户")

    client.post(
        "/api/v1/jd/analyze",
        json={"jd_text": "岗位职责：负责 Python 后端开发与接口维护。"},
    )
    intro_response = client.post(
        "/api/v1/intro/generate",
        json={
            "target_role": "Python 后端开发实习生",
            "major": "计算机科学与技术",
            "education": "本科应届毕业生",
            "project_experience": "独立完成过一个 Flask 校园项目，负责接口开发、数据库设计和登录鉴权。",
        },
    )
    intro_report_id = intro_response.get_json()["data"]["report_id"]

    list_response = client.get("/api/v1/reports/?feature_key=intro_generation")
    list_payload = list_response.get_json()

    assert list_response.status_code == 200
    assert len(list_payload["data"]["items"]) >= 1
    assert all(item["feature_key"] == "intro_generation" for item in list_payload["data"]["items"])

    detail_response = client.get(f"/api/v1/reports/{intro_report_id}")
    detail_payload = detail_response.get_json()

    assert detail_response.status_code == 200
    assert "/intro/?" in detail_payload["data"]["continue_url"]


def test_report_list_should_support_keyword_search():
    """
    历史报告列表应支持按关键词搜索标题和摘要。
    """

    client = create_test_client()
    register_and_login_with_identity(client, email="reportsearch@example.com", nickname="搜索测试用户")

    client.post(
        "/api/v1/jd/analyze",
        json={"jd_text": "岗位职责：负责 Python 后端开发与接口维护。"},
    )
    client.post(
        "/api/v1/intro/generate",
        json={
            "target_role": "数据分析实习生",
            "major": "统计学",
            "education": "本科应届毕业生",
            "project_experience": "完成过校园问卷分析项目，负责数据清洗、可视化和结论汇报。",
        },
    )

    list_response = client.get("/api/v1/reports/?keyword=数据分析")
    list_payload = list_response.get_json()

    assert list_response.status_code == 200
    assert list_payload["data"]["pagination"]["total"] >= 1
    assert any("数据分析" in item["title"] or "数据分析" in item["input_summary"] for item in list_payload["data"]["items"])


def test_report_list_should_support_sorting():
    """
    历史报告列表应支持按标题排序。
    """

    client = create_test_client()
    register_and_login_with_identity(client, email="reportsort@example.com", nickname="排序测试用户")

    client.post(
        "/api/v1/intro/generate",
        json={
            "target_role": "Z岗位",
            "major": "计算机科学与技术",
            "education": "本科应届毕业生",
            "project_experience": "完成过一个后端项目，负责接口开发、联调排查和部署支持工作。",
        },
    )
    client.post(
        "/api/v1/intro/generate",
        json={
            "target_role": "A岗位",
            "major": "计算机科学与技术",
            "education": "本科应届毕业生",
            "project_experience": "完成过一个数据项目，负责数据清洗、分析建模和结果汇报工作。",
        },
    )

    asc_response = client.get("/api/v1/reports/?sort_by=title_asc")
    desc_response = client.get("/api/v1/reports/?sort_by=title_desc")
    asc_payload = asc_response.get_json()
    desc_payload = desc_response.get_json()

    assert asc_response.status_code == 200
    assert desc_response.status_code == 200
    assert asc_payload["data"]["filters"]["sort_by"] == "title_asc"
    assert desc_payload["data"]["filters"]["sort_by"] == "title_desc"
    assert asc_payload["data"]["items"][0]["title"].startswith("A岗位")
    assert desc_payload["data"]["items"][0]["title"].startswith("Z岗位")


def test_report_list_should_support_date_range_filter():
    """
    历史报告列表应支持按日期范围筛选。
    """

    app = create_app("testing")
    app.config["TESTING"] = True
    client = app.test_client()
    register_and_login_with_identity(client, email="reportdate@example.com", nickname="日期测试用户")

    first_response = client.post(
        "/api/v1/jd/analyze",
        json={"jd_text": "岗位职责：负责 Python 后端开发与接口维护，这是一条较早的日期测试记录。"},
    )
    second_response = client.post(
        "/api/v1/jd/analyze",
        json={"jd_text": "岗位职责：负责 Python 后端开发与接口维护，这是一条较新的日期测试记录。"},
    )

    first_report_id = first_response.get_json()["data"]["report_id"]
    second_report_id = second_response.get_json()["data"]["report_id"]
    today = datetime.now(UTC)
    yesterday = today - timedelta(days=1)

    with app.app_context():
        first_report = db.session.get(ReportRecord, first_report_id)
        second_report = db.session.get(ReportRecord, second_report_id)
        first_report.created_at = yesterday
        second_report.created_at = today
        db.session.commit()

    date_response = client.get(f"/api/v1/reports/?start_date={today.strftime('%Y-%m-%d')}")
    date_payload = date_response.get_json()

    assert date_response.status_code == 200
    assert date_payload["data"]["pagination"]["total"] == 1
    assert date_payload["data"]["items"][0]["id"] == second_report_id

    page_response = client.get(f"/reports/?start_date={today.strftime('%Y-%m-%d')}&sort_by=created_desc")
    page_text = page_response.get_data(as_text=True)

    assert page_response.status_code == 200
    assert 'name="start_date"' in page_text
    assert f'value="{today.strftime("%Y-%m-%d")}"' in page_text


def test_report_page_should_support_pagination():
    """
    历史报告页面应支持分页展示，避免单页过长。
    """

    client = create_test_client()
    register_and_login_with_identity(client, email="reportpage@example.com", nickname="分页测试用户")

    for index in range(9):
        client.post(
            "/api/v1/jd/analyze",
            json={"jd_text": f"岗位职责：负责 Python 后端开发与接口维护，第 {index} 条测试记录需要足够长。"},
        )

    first_page_response = client.get("/reports/")
    second_page_response = client.get("/reports/?page=2")

    assert first_page_response.status_code == 200
    assert second_page_response.status_code == 200

    first_page_text = first_page_response.get_data(as_text=True)
    second_page_text = second_page_response.get_data(as_text=True)

    assert 'data-role="report-current-page">1<' in first_page_text
    assert 'data-role="report-total-pages">2<' in first_page_text
    assert 'data-role="report-current-page">2<' in second_page_text
    assert 'data-role="report-total-pages">2<' in second_page_text


def test_report_should_be_deletable():
    """
    用户应能删除自己的历史报告。
    """

    client = create_test_client()
    register_and_login(client)

    analysis_response = client.post(
        "/api/v1/jd/analyze",
        json={"jd_text": "岗位职责：负责 Python 后端开发与接口维护。"},
    )
    report_id = analysis_response.get_json()["data"]["report_id"]

    delete_response = client.delete(f"/api/v1/reports/{report_id}")
    detail_response = client.get(f"/api/v1/reports/{report_id}")

    assert delete_response.status_code == 200
    assert detail_response.status_code == 404


def test_report_list_should_be_empty_after_deleting_last_report():
    """
    删除最后一条历史报告后，列表接口应返回空结果。
    """

    client = create_test_client()
    register_and_login_with_identity(client, email="reportdeleteempty@example.com", nickname="删除空状态测试用户")

    analysis_response = client.post(
        "/api/v1/jd/analyze",
        json={"jd_text": "岗位职责：负责 Python 后端开发与接口维护，这是一条用于删除测试的记录。"},
    )
    report_id = analysis_response.get_json()["data"]["report_id"]

    delete_response = client.delete(f"/api/v1/reports/{report_id}")
    list_response = client.get("/api/v1/reports/")
    list_payload = list_response.get_json()

    assert delete_response.status_code == 200
    assert list_response.status_code == 200
    assert list_payload["data"]["pagination"]["total"] == 0
    assert list_payload["data"]["items"] == []
