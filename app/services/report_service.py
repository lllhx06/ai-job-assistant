"""
历史报告服务。
"""

from datetime import datetime
from io import BytesIO
from typing import Any
from urllib.parse import quote

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.repositories.report_record_repository import ReportRecordRepository


class ReportService:
    """
    历史报告核心服务。
    """

    FEATURE_NAMES = {
        "jd_analysis": "岗位 JD 分析",
        "intro_generation": "自我介绍生成",
        "interview_questions": "面试题生成",
        "resume_optimization": "简历优化",
        "mock_interview": "模拟面试",
    }

    EXPORT_SECTION_TITLES = {
        "jd_analysis": "分析结果",
        "intro_generation": "生成结果",
        "interview_questions": "题目报告",
        "resume_optimization": "优化报告",
        "mock_interview": "评估报告",
    }

    PDF_FONT_NAME = "AiJobAssistantChineseFont"
    PDF_FONT_PATHS = [
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/simsun.ttc",
    ]
    PDF_BRAND_PRIMARY = colors.HexColor("#123C73")
    PDF_BRAND_SECONDARY = colors.HexColor("#2F6FDB")
    PDF_SURFACE_LIGHT = colors.HexColor("#F5F8FD")
    PDF_SURFACE_WHITE = colors.HexColor("#FFFFFF")
    PDF_BORDER = colors.HexColor("#D8E2F0")
    PDF_TEXT_PRIMARY = colors.HexColor("#14263F")
    PDF_TEXT_MUTED = colors.HexColor("#5B6B81")
    PDF_SCORE_BG = colors.HexColor("#EAF2FF")
    PDF_SCORE_BORDER = colors.HexColor("#C4D7F7")

    @staticmethod
    def create_report(
        user_id: int,
        feature_key: str,
        title: str,
        input_summary: str,
        result_payload: dict[str, Any],
    ):
        """
        保存一条历史报告。
        """

        feature_name = ReportService.FEATURE_NAMES.get(feature_key, feature_key)
        return ReportRecordRepository.create(
            user_id=user_id,
            feature_key=feature_key,
            feature_name=feature_name,
            title=title,
            input_summary=input_summary,
            result_payload=result_payload,
        )

    @staticmethod
    def list_reports(
        user_id: int,
        limit: int = 30,
        feature_key: str | None = None,
        keyword: str | None = None,
        page: int = 1,
        sort_by: str = "created_desc",
        start_date: str | None = None,
        end_date: str | None = None,
    ) -> dict[str, Any]:
        """
        获取用户报告列表。
        """

        reports, total = ReportRecordRepository.list_recent_by_user(
            user_id=user_id,
            limit=limit,
            feature_key=feature_key,
            keyword=keyword,
            page=page,
            sort_by=sort_by,
            start_date=start_date,
            end_date=end_date,
        )
        safe_limit = max(1, limit)
        safe_page = max(1, page)
        total_pages = max(1, (total + safe_limit - 1) // safe_limit) if total else 1

        sort_options = {
            "created_desc": "最新优先",
            "created_asc": "最早优先",
            "title_asc": "标题 A-Z",
            "title_desc": "标题 Z-A",
        }
        safe_sort_by = sort_by if sort_by in sort_options else "created_desc"

        return {
            "items": [report.to_dict() for report in reports],
            "reports": [report.to_dict() for report in reports],
            "pagination": {
                "page": safe_page,
                "limit": safe_limit,
                "total": total,
                "total_pages": total_pages,
                "has_prev": safe_page > 1,
                "has_next": safe_page < total_pages,
                "prev_page": safe_page - 1 if safe_page > 1 else 1,
                "next_page": safe_page + 1 if safe_page < total_pages else total_pages,
            },
            "filters": {
                "feature_key": feature_key or "",
                "keyword": keyword or "",
                "sort_by": safe_sort_by,
                "start_date": start_date or "",
                "end_date": end_date or "",
            },
            "sort_options": sort_options,
        }

    @staticmethod
    def get_report_detail(user_id: int, report_id: int) -> dict[str, Any] | None:
        """
        获取用户报告详情。
        """

        report = ReportRecordRepository.get_by_id(report_id)
        if not report or report.user_id != user_id:
            return None

        payload = report.to_dict()
        payload["result"] = report.get_result()
        payload["continue_url"] = ReportService.build_continue_url(report.feature_key, payload)
        return payload

    @staticmethod
    def build_report_view_model(detail: dict[str, Any]) -> dict[str, Any]:
        """
        将报告详情转换为更适合网页详情页展示的统一结构。

        设计目的：
        1. 模板层尽量只负责展示，不承担复杂业务判断。
        2. 不同功能模块输出统一成“摘要 + 指标 + 内容区块”结构。
        3. 后续如果新增导出、分享、打印等页面能力，可以继续复用这个视图模型。
        """

        result = (detail.get("result") or {}).copy()
        result.pop("meta", None)

        feature_key = detail.get("feature_key", "")
        builder_map = {
            "jd_analysis": ReportService._build_jd_report_view_model,
            "intro_generation": ReportService._build_intro_report_view_model,
            "interview_questions": ReportService._build_interview_report_view_model,
            "resume_optimization": ReportService._build_resume_report_view_model,
            "mock_interview": ReportService._build_mock_report_view_model,
        }
        builder = builder_map.get(feature_key, ReportService._build_generic_report_view_model)
        feature_view = builder(result)

        summary = feature_view.get("summary") or ReportService._build_default_summary(detail, result)

        return {
            "id": detail.get("id"),
            "title": detail.get("title", "未命名报告"),
            "feature_key": feature_key,
            "feature_name": detail.get("feature_name", ReportService.FEATURE_NAMES.get(feature_key, "历史报告")),
            "created_at": detail.get("created_at", ""),
            "created_at_label": ReportService._format_report_date(detail.get("created_at", "")),
            "input_summary": detail.get("input_summary", ""),
            "summary": summary,
            "metrics": feature_view.get("metrics", []),
            "sections": feature_view.get("sections", []),
            "continue_url": detail.get("continue_url", "/dashboard/"),
            "export_text_url": f"/api/v1/reports/{detail.get('id')}/export",
            "export_pdf_url": f"/api/v1/reports/{detail.get('id')}/export/pdf",
            "delete_api_url": f"/api/v1/reports/{detail.get('id')}",
        }

    @staticmethod
    def delete_report(user_id: int, report_id: int) -> bool:
        """
        删除用户自己的某一份报告。
        """

        report = ReportRecordRepository.get_by_id(report_id)
        if not report or report.user_id != user_id:
            return False

        ReportRecordRepository.delete(report)
        return True

    @staticmethod
    def _build_jd_report_view_model(result: dict[str, Any]) -> dict[str, Any]:
        """
        构建 JD 分析详情页展示数据。
        """

        focus_items = []
        for item in result.get("interview_focus", []):
            focus_items.append(
                {
                    "title": item.get("topic", "未命名重点"),
                    "content": item.get("reason", "暂无说明"),
                }
            )

        learning_items = []
        for item in result.get("learning_path", []):
            learning_items.append(
                {
                    "title": item.get("stage", "未命名阶段"),
                    "content": ReportService._join_parts(
                        [
                            item.get("goal", ""),
                            f"建议动作：{'；'.join(item.get('tasks', []))}" if item.get("tasks") else "",
                        ]
                    ),
                }
            )

        priority_items = []
        for item in result.get("skill_priority", []):
            priority_items.append(
                {
                    "title": item.get("skill", "未命名技能"),
                    "badge": item.get("priority", "未标注"),
                    "content": item.get("reason", "暂无说明"),
                }
            )

        return {
            "summary": result.get("summary", ""),
            "metrics": [
                {"label": "核心技能", "value": str(len(result.get("core_skills", [])))},
                {"label": "面试重点", "value": str(len(result.get("interview_focus", [])))},
                {"label": "学习阶段", "value": str(len(result.get("learning_path", [])))},
            ],
            "sections": [
                {
                    "title": "核心技能",
                    "layout": "tags",
                    "items": result.get("core_skills", []),
                },
                {
                    "title": "面试重点",
                    "layout": "stack",
                    "items": focus_items,
                },
                {
                    "title": "学习路线",
                    "layout": "stack",
                    "items": learning_items,
                },
                {
                    "title": "技能优先级",
                    "layout": "stack",
                    "items": priority_items,
                },
            ],
        }

    @staticmethod
    def _build_intro_report_view_model(result: dict[str, Any]) -> dict[str, Any]:
        """
        构建自我介绍详情页展示数据。
        """

        return {
            "summary": result.get("summary", ""),
            "metrics": [
                {"label": "输出版本", "value": "3 个"},
                {"label": "表达提示", "value": str(len(result.get("speaking_tips", [])))},
                {"label": "建议关键词", "value": str(len(result.get("highlight_keywords", [])))},
            ],
            "sections": [
                {
                    "title": "30 秒版本",
                    "layout": "paragraph",
                    "content": result.get("intro_30s", ""),
                },
                {
                    "title": "1 分钟版本",
                    "layout": "paragraph",
                    "content": result.get("intro_1m", ""),
                },
                {
                    "title": "3 分钟版本",
                    "layout": "paragraph",
                    "content": result.get("intro_3m", ""),
                },
                {
                    "title": "表达提示",
                    "layout": "bullets",
                    "items": result.get("speaking_tips", []),
                },
                {
                    "title": "建议突出关键词",
                    "layout": "tags",
                    "items": result.get("highlight_keywords", []),
                },
            ],
        }

    @staticmethod
    def _build_interview_report_view_model(result: dict[str, Any]) -> dict[str, Any]:
        """
        构建面试题详情页展示数据。
        """

        grouped_questions = []
        total_questions = 0
        for group in result.get("question_groups", []):
            question_cards = []
            for question_item in group.get("questions", []):
                total_questions += 1
                question_cards.append(
                    {
                        "title": question_item.get("question", "暂无题目"),
                        "content": ReportService._join_parts(
                            [
                                f"标准答案：{question_item.get('answer', '暂无答案')}",
                                f"面试官追问：{question_item.get('follow_up', '暂无追问')}",
                            ]
                        ),
                    }
                )

            grouped_questions.append(
                {
                    "title": group.get("category", "未命名分类"),
                    "layout": "stack",
                    "items": question_cards,
                }
            )

        sections = []
        if result.get("role_name"):
            sections.append(
                {
                    "title": "目标岗位",
                    "layout": "paragraph",
                    "content": result.get("role_name", ""),
                }
            )
        sections.extend(grouped_questions)
        sections.append(
            {
                "title": "准备建议",
                "layout": "bullets",
                "items": result.get("prep_tips", []),
            }
        )

        return {
            "summary": result.get("summary", ""),
            "metrics": [
                {"label": "题目分类", "value": str(len(result.get("question_groups", [])))},
                {"label": "高频题目", "value": str(total_questions)},
                {"label": "准备建议", "value": str(len(result.get("prep_tips", [])))},
            ],
            "sections": sections,
        }

    @staticmethod
    def _build_resume_report_view_model(result: dict[str, Any]) -> dict[str, Any]:
        """
        构建简历优化详情页展示数据。
        """

        issue_items = []
        for item in result.get("issues", []):
            issue_items.append(
                {
                    "title": item.get("title", "未命名问题"),
                    "content": item.get("detail", "暂无说明"),
                }
            )

        optimized_items = []
        for item in result.get("optimized_project_descriptions", []):
            optimized_items.append(
                {
                    "title": item.get("original_hint", "原项目描述"),
                    "content": item.get("optimized_version", "暂无改写内容"),
                }
            )

        sections = []
        if result.get("resume_text_preview"):
            sections.append(
                {
                    "title": "简历解析预览",
                    "layout": "paragraph",
                    "content": result.get("resume_text_preview", ""),
                }
            )
        sections.extend(
            [
                {
                    "title": "主要问题",
                    "layout": "stack",
                    "items": issue_items,
                },
                {
                    "title": "优化建议",
                    "layout": "bullets",
                    "items": result.get("suggestions", []),
                },
                {
                    "title": "优化后的项目描述参考",
                    "layout": "stack",
                    "items": optimized_items,
                },
            ]
        )

        metrics = [
            {"label": "简历评分", "value": f"{result.get('score', 0)} 分"},
            {"label": "主要问题", "value": str(len(result.get("issues", [])))},
            {"label": "改写建议", "value": str(len(result.get("optimized_project_descriptions", [])))},
        ]

        return {
            "summary": result.get("summary", ""),
            "metrics": metrics,
            "sections": sections,
        }

    @staticmethod
    def _build_mock_report_view_model(result: dict[str, Any]) -> dict[str, Any]:
        """
        构建模拟面试详情页展示数据。
        """

        metrics = []
        if result.get("professional_score") is not None:
            metrics.append({"label": "专业能力", "value": f"{result['professional_score']} 分"})
        if result.get("communication_score") is not None:
            metrics.append({"label": "表达能力", "value": f"{result['communication_score']} 分"})
        if result.get("overall_score") is not None:
            metrics.append({"label": "综合评分", "value": f"{result['overall_score']} 分"})

        return {
            "summary": result.get("summary", ""),
            "metrics": metrics,
            "sections": [
                {
                    "title": "表现亮点",
                    "layout": "bullets",
                    "items": result.get("strengths", []),
                },
                {
                    "title": "待提升点",
                    "layout": "bullets",
                    "items": result.get("weaknesses", []),
                },
                {
                    "title": "下一步建议",
                    "layout": "bullets",
                    "items": result.get("suggestions", []),
                },
            ],
        }

    @staticmethod
    def _build_generic_report_view_model(result: dict[str, Any]) -> dict[str, Any]:
        """
        未命中特定模块时的通用详情页展示数据。
        """

        sections = []
        for key, value in result.items():
            sections.append(
                {
                    "title": ReportService._humanize_key(str(key)),
                    "layout": "paragraph",
                    "content": ReportService._stringify_value_for_paragraph(value),
                }
            )

        return {
            "summary": "",
            "metrics": [],
            "sections": sections,
        }

    @staticmethod
    def _build_default_summary(detail: dict[str, Any], result: dict[str, Any]) -> str:
        """
        当结构化结果没有 summary 字段时，生成一个兜底摘要。
        """

        feature_name = detail.get("feature_name", "历史报告")
        if result:
            return f"这是一份来自“{feature_name}”的历史报告，系统已为你整理出主要内容，便于回看、导出与继续迭代。"
        return f"这是一份来自“{feature_name}”的历史报告，目前可查看基础信息并继续使用原功能。"

    @staticmethod
    def _join_parts(parts: list[str]) -> str:
        """
        将多段文本拼接成适合展示的一段话，同时过滤空值。
        """

        normalized_parts = [str(part).strip() for part in parts if str(part).strip()]
        return " ".join(normalized_parts)

    @staticmethod
    def build_continue_url(feature_key: str, payload: dict[str, Any]) -> str:
        """
        根据报告内容构建“继续使用”入口。
        """

        input_summary = payload.get("input_summary", "")
        result = payload.get("result", {}) or {}

        if feature_key == "jd_analysis":
            return f"/jd/?jd_text={ReportService._url_encode(input_summary)}"

        if feature_key == "intro_generation":
            summary_text = input_summary or ""
            major = ""
            education = ""
            if "专业：" in summary_text and "｜学历：" in summary_text:
                parts = summary_text.split("｜学历：", maxsplit=1)
                major = parts[0].replace("专业：", "").strip()
                education = parts[1].strip()

            target_role = result.get("highlight_keywords", [""])[2] if len(result.get("highlight_keywords", [])) >= 3 else ""
            project_experience = result.get("intro_3m", "")
            return (
                "/intro/?"
                f"target_role={ReportService._url_encode(target_role)}&"
                f"major={ReportService._url_encode(major)}&"
                f"education={ReportService._url_encode(education)}&"
                f"project_experience={ReportService._url_encode(project_experience)}"
            )

        if feature_key == "interview_questions":
            role_name = input_summary
            jd_text = ""
            return (
                "/interview/?"
                f"role_name={ReportService._url_encode(role_name)}&"
                f"jd_text={ReportService._url_encode(jd_text)}"
            )

        if feature_key == "resume_optimization":
            return f"/resume/?target_role={ReportService._url_encode(input_summary)}"

        if feature_key == "mock_interview":
            return f"/mock-interview/?role_name={ReportService._url_encode(input_summary)}"

        return "/dashboard/"

    @staticmethod
    def _url_encode(value: str) -> str:
        """
        对继续使用链接中的参数做安全编码。
        """

        return quote(str(value or ""))

    @staticmethod
    def export_report_text(user_id: int, report_id: int) -> str | None:
        """
        导出为纯文本报告。
        """

        detail = ReportService.get_report_detail(user_id=user_id, report_id=report_id)
        if not detail:
            return None

        result = detail["result"].copy()
        result.pop("meta", None)
        lines = [
            "AI 求职助手报告",
            "=" * 28,
            f"报告标题：{detail['title']}",
            f"生成时间：{ReportService._format_report_date(detail['created_at'])}",
            f"输入摘要：{detail['input_summary']}",
            "",
            f"一、{ReportService.EXPORT_SECTION_TITLES.get(detail['feature_key'], '报告内容')}",
        ]

        formatter = ReportService._get_export_formatter(detail["feature_key"])
        lines.extend(formatter(result))

        return "\n".join(lines)

    @staticmethod
    def export_report_pdf(user_id: int, report_id: int) -> bytes | None:
        """
        导出为正式 PDF 报告。
        """

        detail = ReportService.get_report_detail(user_id=user_id, report_id=report_id)
        if not detail:
            return None

        ReportService._ensure_pdf_font_registered()

        buffer = BytesIO()
        document = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            leftMargin=18 * mm,
            rightMargin=18 * mm,
            topMargin=16 * mm,
            bottomMargin=16 * mm,
            title=detail["title"],
            author="AI 求职助手",
        )

        styles = ReportService._build_pdf_styles()
        story = ReportService._build_pdf_story(detail=detail, styles=styles)
        document.build(
            story,
            onFirstPage=ReportService._draw_pdf_page_frame,
            onLaterPages=ReportService._draw_pdf_page_frame,
        )
        return buffer.getvalue()

    @staticmethod
    def _get_export_formatter(feature_key: str):
        """
        根据功能模块选择对应的导出格式化函数。
        """

        formatter_map = {
            "jd_analysis": ReportService._format_jd_report,
            "intro_generation": ReportService._format_intro_report,
            "interview_questions": ReportService._format_interview_report,
            "resume_optimization": ReportService._format_resume_report,
            "mock_interview": ReportService._format_mock_interview_report,
        }
        return formatter_map.get(feature_key, ReportService._format_generic_report)

    @staticmethod
    def _build_pdf_story(detail: dict[str, Any], styles: dict[str, ParagraphStyle]) -> list[Any]:
        """
        构建 PDF 报告内容。
        """

        result = detail["result"].copy()
        result.pop("meta", None)

        story: list[Any] = []
        story.extend(ReportService._build_pdf_hero(detail=detail, styles=styles))
        story.extend(ReportService._build_pdf_summary_cards(detail=detail, styles=styles))
        story.extend(ReportService._build_pdf_score_cards(detail=detail, result=result, styles=styles))

        section_title = ReportService.EXPORT_SECTION_TITLES.get(detail["feature_key"], "报告内容")
        story.append(Paragraph(f"一、{section_title}", styles["section"]))
        story.extend(ReportService._build_pdf_sections(detail["feature_key"], result, styles))
        return story

    @staticmethod
    def _build_pdf_hero(detail: dict[str, Any], styles: dict[str, ParagraphStyle]) -> list[Any]:
        """
        构建 PDF 顶部品牌头图区域。
        """

        hero_content = [
            Paragraph("AI 求职助手", styles["hero_eyebrow"]),
            Paragraph("求职准备正式报告", styles["title"]),
            Paragraph(detail["title"], styles["hero_title"]),
            Paragraph("面向大学生、应届生与实习生的求职准备报告。内容已自动整理为可阅读、可复盘、可分享的正式文档。", styles["hero_body"]),
        ]

        hero_table = Table(
            [[item] for item in hero_content],
            colWidths=[174 * mm],
            style=TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), ReportService.PDF_BRAND_PRIMARY),
                    ("BOX", (0, 0), (-1, -1), 0.8, ReportService.PDF_BRAND_PRIMARY),
                    ("LEFTPADDING", (0, 0), (-1, -1), 16),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 16),
                    ("TOPPADDING", (0, 0), (-1, -1), 8),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ]
            ),
        )
        return [hero_table, Spacer(1, 10)]

    @staticmethod
    def _build_pdf_summary_cards(detail: dict[str, Any], styles: dict[str, ParagraphStyle]) -> list[Any]:
        """
        构建 PDF 摘要信息卡片区域。
        """

        cards = [
            ReportService._build_info_card("报告标题", detail["title"], styles),
            ReportService._build_info_card("生成时间", ReportService._format_report_date(detail["created_at"]), styles),
        ]

        summary_table = Table(
            [[cards[0], cards[1]]],
            colWidths=[85 * mm, 85 * mm],
            style=TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                    ("TOPPADDING", (0, 0), (-1, -1), 0),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
                ]
            ),
        )
        input_summary_block = ReportService._append_pdf_paragraph_block("输入摘要", detail["input_summary"], styles)
        return [summary_table, Spacer(1, 6), *input_summary_block, Spacer(1, 4)]

    @staticmethod
    def _build_pdf_score_cards(
        detail: dict[str, Any],
        result: dict[str, Any],
        styles: dict[str, ParagraphStyle],
    ) -> list[Any]:
        """
        对有评分的报告输出更醒目的得分卡片。
        """

        score_items: list[tuple[str, str]] = []

        if detail["feature_key"] == "resume_optimization" and result.get("score") is not None:
            score_items.append(("简历评分", f"{result['score']} 分"))

        if detail["feature_key"] == "mock_interview":
            if result.get("professional_score") is not None:
                score_items.append(("专业能力", f"{result['professional_score']} 分"))
            if result.get("communication_score") is not None:
                score_items.append(("表达能力", f"{result['communication_score']} 分"))
            if result.get("overall_score") is not None:
                score_items.append(("综合评分", f"{result['overall_score']} 分"))

        if not score_items:
            return []

        score_cards = [ReportService._build_score_card(label, value, styles) for label, value in score_items]
        score_rows = [score_cards]
        score_table = Table(
            score_rows,
            colWidths=[174 * mm / max(1, len(score_cards))] * len(score_cards),
            style=TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                    ("TOPPADDING", (0, 0), (-1, -1), 0),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
                ]
            ),
        )
        return [score_table, Spacer(1, 10)]

    @staticmethod
    def _build_pdf_sections(feature_key: str, result: dict[str, Any], styles: dict[str, ParagraphStyle]) -> list[Any]:
        """
        按功能模块构建 PDF 正文。
        """

        builder_map = {
            "jd_analysis": ReportService._build_jd_pdf_sections,
            "intro_generation": ReportService._build_intro_pdf_sections,
            "interview_questions": ReportService._build_interview_pdf_sections,
            "resume_optimization": ReportService._build_resume_pdf_sections,
            "mock_interview": ReportService._build_mock_pdf_sections,
        }
        builder = builder_map.get(feature_key, ReportService._build_generic_pdf_sections)
        return builder(result, styles)

    @staticmethod
    def _build_jd_pdf_sections(result: dict[str, Any], styles: dict[str, ParagraphStyle]) -> list[Any]:
        """
        构建 JD 分析报告 PDF 内容。
        """

        story: list[Any] = []
        story.extend(ReportService._append_pdf_paragraph_block("岗位判断", result.get("summary"), styles))
        story.extend(ReportService._append_pdf_list_block("二、核心技能", result.get("core_skills", []), styles))

        focus_items = []
        for item in result.get("interview_focus", []):
            line = item.get("topic", "未命名重点")
            if item.get("reason"):
                line = f"{line}：{item['reason']}"
            focus_items.append(line)
        story.extend(ReportService._append_pdf_list_block("三、面试重点", focus_items, styles))

        learning_items = []
        for item in result.get("learning_path", []):
            stage = item.get("stage", "未命名阶段")
            goal = item.get("goal", "未提供阶段目标")
            tasks = "；".join(item.get("tasks", []))
            content = f"{stage}：{goal}"
            if tasks:
                content = f"{content}。建议动作：{tasks}"
            learning_items.append(content)
        story.extend(ReportService._append_pdf_list_block("四、学习路线", learning_items, styles))

        priority_items = []
        for item in result.get("skill_priority", []):
            skill = item.get("skill", "未命名技能")
            priority = item.get("priority", "未标注")
            reason = item.get("reason", "暂无说明")
            priority_items.append(f"{skill}（优先级：{priority}）：{reason}")
        story.extend(ReportService._append_pdf_list_block("五、技能优先级", priority_items, styles))
        return story

    @staticmethod
    def _build_intro_pdf_sections(result: dict[str, Any], styles: dict[str, ParagraphStyle]) -> list[Any]:
        """
        构建自我介绍报告 PDF 内容。
        """

        story: list[Any] = []
        story.extend(ReportService._append_pdf_paragraph_block("定位总结", result.get("summary"), styles))
        story.extend(ReportService._append_pdf_paragraph_block("二、30 秒版本", result.get("intro_30s"), styles))
        story.extend(ReportService._append_pdf_paragraph_block("三、1 分钟版本", result.get("intro_1m"), styles))
        story.extend(ReportService._append_pdf_paragraph_block("四、3 分钟版本", result.get("intro_3m"), styles))
        story.extend(ReportService._append_pdf_list_block("五、表达提示", result.get("speaking_tips", []), styles))

        keywords = result.get("highlight_keywords", [])
        if keywords:
            story.extend(
                ReportService._append_pdf_paragraph_block(
                    "六、建议突出关键词",
                    "、".join(str(item) for item in keywords if item),
                    styles,
                )
            )
        return story

    @staticmethod
    def _build_interview_pdf_sections(result: dict[str, Any], styles: dict[str, ParagraphStyle]) -> list[Any]:
        """
        构建面试题报告 PDF 内容。
        """

        story: list[Any] = []

        if result.get("role_name"):
            story.extend(ReportService._append_pdf_paragraph_block("目标岗位", result.get("role_name"), styles))
        story.extend(ReportService._append_pdf_paragraph_block("准备总结", result.get("summary"), styles))

        story.append(Paragraph("二、高频面试题", styles["section"]))
        for group_index, group in enumerate(result.get("question_groups", []), start=1):
            story.append(Paragraph(f"{group_index}. {ReportService._escape_pdf_text(group.get('category', '未命名分类'))}", styles["subsection"]))
            for question_index, question_item in enumerate(group.get("questions", []), start=1):
                story.append(
                    Paragraph(
                        f"{group_index}.{question_index} 问题：{ReportService._escape_pdf_text(question_item.get('question', '暂无题目'))}",
                        styles["body"],
                    )
                )
                if question_item.get("answer"):
                    story.append(
                        Paragraph(
                            f"参考回答：{ReportService._escape_pdf_text(question_item['answer'])}",
                            styles["list"],
                        )
                    )
                if question_item.get("follow_up"):
                    story.append(
                        Paragraph(
                            f"面试官可能追问：{ReportService._escape_pdf_text(question_item['follow_up'])}",
                            styles["list"],
                        )
                    )
                story.append(Spacer(1, 4))

        story.extend(ReportService._append_pdf_list_block("三、准备建议", result.get("prep_tips", []), styles))
        return story

    @staticmethod
    def _build_resume_pdf_sections(result: dict[str, Any], styles: dict[str, ParagraphStyle]) -> list[Any]:
        """
        构建简历优化报告 PDF 内容。
        """

        story: list[Any] = []
        if result.get("score") is not None:
            story.extend(ReportService._append_pdf_paragraph_block("简历评分", f"{result['score']} 分", styles))
        story.extend(ReportService._append_pdf_paragraph_block("整体判断", result.get("summary"), styles))

        issue_items = []
        for item in result.get("issues", []):
            title = item.get("title", "未命名问题")
            detail = item.get("detail", "暂无分析")
            issue_items.append(f"{title}：{detail}")
        story.extend(ReportService._append_pdf_list_block("二、主要问题", issue_items, styles))
        story.extend(ReportService._append_pdf_list_block("三、优化建议", result.get("suggestions", []), styles))

        optimized_items = []
        for item in result.get("optimized_project_descriptions", []):
            hint = item.get("original_hint", "未提供优化方向")
            version = item.get("optimized_version", "暂无推荐写法")
            optimized_items.append(f"{hint}：{version}")
        story.extend(ReportService._append_pdf_list_block("四、优化后的项目描述参考", optimized_items, styles))
        return story

    @staticmethod
    def _build_mock_pdf_sections(result: dict[str, Any], styles: dict[str, ParagraphStyle]) -> list[Any]:
        """
        构建模拟面试报告 PDF 内容。
        """

        story: list[Any] = []
        score_summary = []
        if result.get("professional_score") is not None:
            score_summary.append(f"专业能力：{result['professional_score']} 分")
        if result.get("communication_score") is not None:
            score_summary.append(f"表达能力：{result['communication_score']} 分")
        if result.get("overall_score") is not None:
            score_summary.append(f"综合评分：{result['overall_score']} 分")

        if score_summary:
            story.extend(ReportService._append_pdf_paragraph_block("评分概览", "；".join(score_summary), styles))
        story.extend(ReportService._append_pdf_paragraph_block("整体评价", result.get("summary"), styles))
        story.extend(ReportService._append_pdf_list_block("二、表现亮点", result.get("strengths", []), styles))
        story.extend(ReportService._append_pdf_list_block("三、待提升点", result.get("weaknesses", []), styles))
        story.extend(ReportService._append_pdf_list_block("四、下一步建议", result.get("suggestions", []), styles))
        return story

    @staticmethod
    def _build_generic_pdf_sections(result: dict[str, Any], styles: dict[str, ParagraphStyle]) -> list[Any]:
        """
        未命中特定模块时的通用 PDF 内容。
        """

        story: list[Any] = []
        for key, value in result.items():
            story.extend(
                ReportService._append_pdf_paragraph_block(
                    ReportService._humanize_key(key),
                    ReportService._stringify_value_for_paragraph(value),
                    styles,
                )
            )
        return story

    @staticmethod
    def _append_pdf_paragraph_block(title: str, content: Any, styles: dict[str, ParagraphStyle]) -> list[Any]:
        """
        构建一个标题 + 正文段落块。
        """

        normalized_content = ReportService._stringify_value_for_paragraph(content)
        if not normalized_content:
            normalized_content = "暂无内容"

        content_table = Table(
            [
                [Paragraph(ReportService._escape_pdf_text(title), styles["card_title"])],
                [Paragraph(ReportService._escape_pdf_text(normalized_content), styles["body"])],
            ],
            colWidths=[174 * mm],
            style=TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), ReportService.PDF_SURFACE_WHITE),
                    ("BOX", (0, 0), (-1, -1), 0.6, ReportService.PDF_BORDER),
                    ("LINEBEFORE", (0, 0), (0, -1), 2, ReportService.PDF_BRAND_SECONDARY),
                    ("LEFTPADDING", (0, 0), (-1, -1), 12),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 12),
                    ("TOPPADDING", (0, 0), (-1, -1), 10),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
                ]
            ),
        )

        return [content_table, Spacer(1, 6)]

    @staticmethod
    def _append_pdf_list_block(title: str, items: list[Any], styles: dict[str, ParagraphStyle]) -> list[Any]:
        """
        构建一个标题 + 列表块。
        """

        story: list[Any] = [
            Table(
                [[Paragraph(ReportService._escape_pdf_text(title), styles["card_title"])]],
                colWidths=[174 * mm],
                style=TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, -1), ReportService.PDF_SURFACE_LIGHT),
                        ("BOX", (0, 0), (-1, -1), 0.6, ReportService.PDF_BORDER),
                        ("LEFTPADDING", (0, 0), (-1, -1), 12),
                        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
                        ("TOPPADDING", (0, 0), (-1, -1), 10),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                    ]
                ),
            )
        ]
        normalized_items = items or ["暂无内容"]
        for index, item in enumerate(normalized_items, start=1):
            story.append(
                Table(
                    [
                        [
                            Paragraph(f"{index}", styles["list_index"]),
                            Paragraph(ReportService._escape_pdf_text(str(item)), styles["list"]),
                        ]
                    ],
                    colWidths=[10 * mm, 160 * mm],
                    style=TableStyle(
                        [
                            ("BACKGROUND", (0, 0), (-1, -1), ReportService.PDF_SURFACE_WHITE),
                            ("BOX", (0, 0), (-1, -1), 0.4, ReportService.PDF_BORDER),
                            ("LEFTPADDING", (0, 0), (-1, -1), 10),
                            ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                            ("TOPPADDING", (0, 0), (-1, -1), 8),
                            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                            ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ]
                    ),
                )
            )
        story.append(Spacer(1, 6))
        return story

    @staticmethod
    def _build_pdf_styles() -> dict[str, ParagraphStyle]:
        """
        构建 PDF 使用的样式。
        """

        base_styles = getSampleStyleSheet()
        return {
            "hero_eyebrow": ParagraphStyle(
                "AiJobHeroEyebrow",
                parent=base_styles["BodyText"],
                fontName=ReportService.PDF_FONT_NAME,
                fontSize=9.5,
                leading=14,
                textColor=colors.HexColor("#D8E7FF"),
                spaceAfter=4,
            ),
            "title": ParagraphStyle(
                "AiJobTitle",
                parent=base_styles["Heading1"],
                fontName=ReportService.PDF_FONT_NAME,
                fontSize=18,
                leading=24,
                textColor=colors.HexColor("#FFFFFF"),
                spaceAfter=2,
            ),
            "hero_title": ParagraphStyle(
                "AiJobHeroTitle",
                parent=base_styles["Heading2"],
                fontName=ReportService.PDF_FONT_NAME,
                fontSize=13,
                leading=20,
                textColor=colors.HexColor("#EAF2FF"),
                spaceAfter=8,
            ),
            "hero_body": ParagraphStyle(
                "AiJobHeroBody",
                parent=base_styles["BodyText"],
                fontName=ReportService.PDF_FONT_NAME,
                fontSize=10,
                leading=16,
                textColor=colors.HexColor("#D9E5F8"),
            ),
            "section": ParagraphStyle(
                "AiJobSection",
                parent=base_styles["Heading2"],
                fontName=ReportService.PDF_FONT_NAME,
                fontSize=13.5,
                leading=20,
                textColor=ReportService.PDF_BRAND_PRIMARY,
                spaceBefore=2,
                spaceAfter=8,
            ),
            "subsection": ParagraphStyle(
                "AiJobSubsection",
                parent=base_styles["Heading3"],
                fontName=ReportService.PDF_FONT_NAME,
                fontSize=11,
                leading=16,
                textColor=ReportService.PDF_BRAND_PRIMARY,
                spaceBefore=2,
                spaceAfter=4,
            ),
            "card_title": ParagraphStyle(
                "AiJobCardTitle",
                parent=base_styles["Heading3"],
                fontName=ReportService.PDF_FONT_NAME,
                fontSize=11,
                leading=16,
                textColor=ReportService.PDF_BRAND_PRIMARY,
                spaceAfter=4,
            ),
            "body": ParagraphStyle(
                "AiJobBody",
                parent=base_styles["BodyText"],
                fontName=ReportService.PDF_FONT_NAME,
                fontSize=10.5,
                leading=17,
                textColor=ReportService.PDF_TEXT_PRIMARY,
            ),
            "list": ParagraphStyle(
                "AiJobList",
                parent=base_styles["BodyText"],
                fontName=ReportService.PDF_FONT_NAME,
                fontSize=10.5,
                leading=17,
                textColor=ReportService.PDF_TEXT_PRIMARY,
            ),
            "list_index": ParagraphStyle(
                "AiJobListIndex",
                parent=base_styles["BodyText"],
                fontName=ReportService.PDF_FONT_NAME,
                fontSize=10.5,
                leading=16,
                alignment=1,
                textColor=ReportService.PDF_BRAND_SECONDARY,
            ),
            "meta_label": ParagraphStyle(
                "AiJobMetaLabel",
                parent=base_styles["BodyText"],
                fontName=ReportService.PDF_FONT_NAME,
                fontSize=9.5,
                leading=13,
                textColor=ReportService.PDF_TEXT_MUTED,
            ),
            "meta_value": ParagraphStyle(
                "AiJobMetaValue",
                parent=base_styles["BodyText"],
                fontName=ReportService.PDF_FONT_NAME,
                fontSize=10.5,
                leading=16,
                textColor=ReportService.PDF_TEXT_PRIMARY,
            ),
            "score_label": ParagraphStyle(
                "AiJobScoreLabel",
                parent=base_styles["BodyText"],
                fontName=ReportService.PDF_FONT_NAME,
                fontSize=9.5,
                leading=13,
                textColor=ReportService.PDF_TEXT_MUTED,
                alignment=1,
            ),
            "score_value": ParagraphStyle(
                "AiJobScoreValue",
                parent=base_styles["Heading2"],
                fontName=ReportService.PDF_FONT_NAME,
                fontSize=16,
                leading=22,
                alignment=1,
                textColor=ReportService.PDF_BRAND_PRIMARY,
            ),
        }

    @staticmethod
    def _build_info_card(
        label: str,
        value: str,
        styles: dict[str, ParagraphStyle],
        width_mm: int = 81,
    ) -> Table:
        """
        构建顶部摘要信息卡片。
        """

        return Table(
            [
                [Paragraph(ReportService._escape_pdf_text(label), styles["meta_label"])],
                [Paragraph(ReportService._escape_pdf_text(value or "暂无内容"), styles["meta_value"])],
            ],
            colWidths=[width_mm * mm],
            style=TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), ReportService.PDF_SURFACE_LIGHT),
                    ("BOX", (0, 0), (-1, -1), 0.6, ReportService.PDF_BORDER),
                    ("LEFTPADDING", (0, 0), (-1, -1), 10),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                    ("TOPPADDING", (0, 0), (-1, -1), 10),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ]
            ),
        )

    @staticmethod
    def _format_report_date(value: str) -> str:
        """
        将报告时间统一格式化为年月日，避免导出内容过长。
        """

        try:
            return datetime.fromisoformat(value).strftime("%Y-%m-%d")
        except ValueError:
            return str(value)[:10]

    @staticmethod
    def _build_score_card(label: str, value: str, styles: dict[str, ParagraphStyle]) -> Table:
        """
        构建评分卡片。
        """

        return Table(
            [
                [Paragraph(ReportService._escape_pdf_text(label), styles["score_label"])],
                [Paragraph(ReportService._escape_pdf_text(value), styles["score_value"])],
            ],
            style=TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), ReportService.PDF_SCORE_BG),
                    ("BOX", (0, 0), (-1, -1), 0.8, ReportService.PDF_SCORE_BORDER),
                    ("LEFTPADDING", (0, 0), (-1, -1), 10),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                    ("TOPPADDING", (0, 0), (-1, -1), 10),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ]
            ),
        )

    @staticmethod
    def _draw_pdf_page_frame(canvas, document) -> None:
        """
        绘制统一的页眉、页脚和页面边框，提升正式感。
        """

        canvas.saveState()
        page_width, page_height = A4

        canvas.setStrokeColor(ReportService.PDF_BORDER)
        canvas.setLineWidth(0.5)
        canvas.roundRect(12 * mm, 10 * mm, page_width - 24 * mm, page_height - 20 * mm, 4 * mm, stroke=1, fill=0)

        canvas.setStrokeColor(ReportService.PDF_BRAND_SECONDARY)
        canvas.setLineWidth(1)
        canvas.line(18 * mm, page_height - 12 * mm, page_width - 18 * mm, page_height - 12 * mm)

        canvas.setFont(ReportService.PDF_FONT_NAME, 9)
        canvas.setFillColor(ReportService.PDF_TEXT_MUTED)
        canvas.drawString(18 * mm, page_height - 9 * mm, "AI 求职助手正式报告")
        canvas.drawRightString(page_width - 18 * mm, page_height - 9 * mm, f"第 {canvas.getPageNumber()} 页")
        canvas.drawString(18 * mm, 8 * mm, "本报告仅用于求职准备与复盘参考。")
        canvas.restoreState()

    @staticmethod
    def _ensure_pdf_font_registered() -> None:
        """
        注册 PDF 中文字体，确保中文内容不会乱码。
        """

        if ReportService.PDF_FONT_NAME in pdfmetrics.getRegisteredFontNames():
            return

        for font_path in ReportService.PDF_FONT_PATHS:
            try:
                pdfmetrics.registerFont(TTFont(ReportService.PDF_FONT_NAME, font_path))
                return
            except (OSError, TypeError):
                continue

        raise RuntimeError("未找到可用的中文字体文件，暂时无法生成 PDF 报告。")

    @staticmethod
    def _format_jd_report(result: dict[str, Any]) -> list[str]:
        """
        导出 JD 分析报告的纯文本内容。
        """

        lines: list[str] = []

        if result.get("summary"):
            lines.extend(["岗位判断：", result["summary"], ""])

        lines.extend(["二、核心技能"])
        lines.extend(ReportService._format_simple_list(result.get("core_skills", [])))
        lines.append("")

        lines.extend(["三、面试重点"])
        for index, item in enumerate(result.get("interview_focus", []), start=1):
            lines.append(f"{index}. {item.get('topic', '未命名重点')}")
            if item.get("reason"):
                lines.append(f"   原因：{item['reason']}")
        lines.append("")

        lines.extend(["四、学习路线"])
        for index, item in enumerate(result.get("learning_path", []), start=1):
            stage = item.get("stage", f"阶段 {index}")
            goal = item.get("goal", "未提供阶段目标")
            lines.append(f"{index}. {stage}：{goal}")
            for task in item.get("tasks", []):
                lines.append(f"   - {task}")
        lines.append("")

        lines.extend(["五、技能优先级"])
        for index, item in enumerate(result.get("skill_priority", []), start=1):
            skill = item.get("skill", "未命名技能")
            priority = item.get("priority", "未标注")
            lines.append(f"{index}. {skill}（优先级：{priority}）")
            if item.get("reason"):
                lines.append(f"   建议理由：{item['reason']}")

        return ReportService._trim_trailing_blank(lines)

    @staticmethod
    def _format_intro_report(result: dict[str, Any]) -> list[str]:
        """
        导出自我介绍报告的纯文本内容。
        """

        lines: list[str] = []

        if result.get("summary"):
            lines.extend(["定位总结：", result["summary"], ""])

        lines.extend(
            [
                "二、30 秒版本",
                result.get("intro_30s", "暂无内容"),
                "",
                "三、1 分钟版本",
                result.get("intro_1m", "暂无内容"),
                "",
                "四、3 分钟版本",
                result.get("intro_3m", "暂无内容"),
                "",
                "五、表达提示",
            ]
        )
        lines.extend(ReportService._format_simple_list(result.get("speaking_tips", [])))

        keywords = result.get("highlight_keywords", [])
        if keywords:
            lines.extend(["", "六、建议突出关键词", "、".join(str(item) for item in keywords if item)])

        return ReportService._trim_trailing_blank(lines)

    @staticmethod
    def _format_interview_report(result: dict[str, Any]) -> list[str]:
        """
        导出面试题报告的纯文本内容。
        """

        lines: list[str] = []

        role_name = result.get("role_name")
        if role_name:
            lines.extend(["目标岗位：", str(role_name), ""])

        if result.get("summary"):
            lines.extend(["准备总结：", result["summary"], ""])

        lines.append("二、高频面试题")
        for group_index, group in enumerate(result.get("question_groups", []), start=1):
            lines.append(f"{group_index}. {group.get('category', '未命名分类')}")
            for question_index, question_item in enumerate(group.get("questions", []), start=1):
                lines.append(f"   {group_index}.{question_index} 问题：{question_item.get('question', '暂无题目')}")
                if question_item.get("answer"):
                    lines.append(f"   参考回答：{question_item['answer']}")
                if question_item.get("follow_up"):
                    lines.append(f"   面试官可能追问：{question_item['follow_up']}")
            lines.append("")

        lines.append("三、准备建议")
        lines.extend(ReportService._format_simple_list(result.get("prep_tips", [])))

        return ReportService._trim_trailing_blank(lines)

    @staticmethod
    def _format_resume_report(result: dict[str, Any]) -> list[str]:
        """
        导出简历优化报告的纯文本内容。
        """

        lines: list[str] = []

        if result.get("score") is not None:
            lines.extend(["简历评分：", f"{result['score']} 分", ""])

        if result.get("summary"):
            lines.extend(["整体判断：", result["summary"], ""])

        lines.append("二、主要问题")
        for index, item in enumerate(result.get("issues", []), start=1):
            lines.append(f"{index}. {item.get('title', '未命名问题')}")
            if item.get("detail"):
                lines.append(f"   分析：{item['detail']}")
        lines.append("")

        lines.append("三、优化建议")
        lines.extend(ReportService._format_simple_list(result.get("suggestions", [])))
        lines.append("")

        lines.append("四、优化后的项目描述参考")
        for index, item in enumerate(result.get("optimized_project_descriptions", []), start=1):
            lines.append(f"{index}. 优化方向提示：{item.get('original_hint', '未提供')}")
            if item.get("optimized_version"):
                lines.append(f"   推荐写法：{item['optimized_version']}")

        return ReportService._trim_trailing_blank(lines)

    @staticmethod
    def _format_mock_interview_report(result: dict[str, Any]) -> list[str]:
        """
        导出模拟面试评估报告的纯文本内容。
        """

        lines: list[str] = []

        score_lines = []
        if result.get("professional_score") is not None:
            score_lines.append(f"专业能力：{result['professional_score']} 分")
        if result.get("communication_score") is not None:
            score_lines.append(f"表达能力：{result['communication_score']} 分")
        if result.get("overall_score") is not None:
            score_lines.append(f"综合评分：{result['overall_score']} 分")

        if score_lines:
            lines.extend(["评分概览：", *score_lines, ""])

        if result.get("summary"):
            lines.extend(["整体评价：", result["summary"], ""])

        lines.append("二、表现亮点")
        lines.extend(ReportService._format_simple_list(result.get("strengths", [])))
        lines.append("")

        lines.append("三、待提升点")
        lines.extend(ReportService._format_simple_list(result.get("weaknesses", [])))
        lines.append("")

        lines.append("四、下一步建议")
        lines.extend(ReportService._format_simple_list(result.get("suggestions", [])))

        return ReportService._trim_trailing_blank(lines)

    @staticmethod
    def _format_generic_report(result: dict[str, Any]) -> list[str]:
        """
        未命中特定模块时，退回到通用导出格式。
        """

        lines: list[str] = []
        for key, value in result.items():
            lines.append(f"{ReportService._humanize_key(key)}：")
            lines.extend(ReportService._stringify_value(value))
            lines.append("")
        return ReportService._trim_trailing_blank(lines)

    @staticmethod
    def _format_simple_list(items: list[Any]) -> list[str]:
        """
        将简单列表格式化为自然语言编号列表。
        """

        if not items:
            return ["1. 暂无内容"]
        return [f"{index}. {item}" for index, item in enumerate(items, start=1)]

    @staticmethod
    def _stringify_value(value: Any) -> list[str]:
        """
        将任意值转成适合导出的文本行。
        """

        if isinstance(value, list):
            if not value:
                return ["暂无内容"]
            return [f"- {item}" for item in value]
        if isinstance(value, dict):
            if not value:
                return ["暂无内容"]
            return [f"- {ReportService._humanize_key(key)}：{item}" for key, item in value.items()]
        return [str(value) if value not in (None, "") else "暂无内容"]

    @staticmethod
    def _stringify_value_for_paragraph(value: Any) -> str:
        """
        将任意值转成适合段落展示的文本。
        """

        if value in (None, ""):
            return ""
        if isinstance(value, list):
            return "；".join(str(item) for item in value if item)
        if isinstance(value, dict):
            return "；".join(
                f"{ReportService._humanize_key(str(key))}：{item}"
                for key, item in value.items()
                if item not in (None, "")
            )
        return str(value)

    @staticmethod
    def _humanize_key(key: str) -> str:
        """
        将技术字段名转换成更可读的中文标签。
        """

        mapping = {
            "core_skills": "核心技能",
            "interview_focus": "面试重点",
            "learning_path": "学习路线",
            "skill_priority": "技能优先级",
            "summary": "总结",
            "intro_30s": "30 秒版本",
            "intro_1m": "1 分钟版本",
            "intro_3m": "3 分钟版本",
            "speaking_tips": "表达提示",
            "highlight_keywords": "关键词",
            "question_groups": "题目分类",
            "prep_tips": "准备建议",
            "score": "评分",
            "issues": "主要问题",
            "suggestions": "优化建议",
            "optimized_project_descriptions": "优化后的项目描述",
            "professional_score": "专业能力评分",
            "communication_score": "表达能力评分",
            "overall_score": "综合评分",
            "strengths": "表现亮点",
            "weaknesses": "待提升点",
        }
        return mapping.get(key, key.replace("_", " "))

    @staticmethod
    def _trim_trailing_blank(lines: list[str]) -> list[str]:
        """
        清理末尾多余空行，让导出文本更紧凑。
        """

        while lines and lines[-1] == "":
            lines.pop()
        return lines

    @staticmethod
    def _escape_pdf_text(value: str) -> str:
        """
        转义 PDF 段落中的特殊字符，避免 XML 解析错误。
        """

        return (
            str(value)
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
        )
