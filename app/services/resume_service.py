"""
简历优化服务。
"""

from typing import Any

from app.prompts.resume_optimization import build_resume_optimization_prompt
from app.services.ai_service import AIService


class ResumeOptimizationService:
    """
    简历优化核心服务。
    """

    @staticmethod
    def analyze(resume_text: str, target_role: str, jd_text: str = "") -> dict[str, Any]:
        """
        分析并优化简历内容。
        """

        prompt = build_resume_optimization_prompt(
            resume_text=resume_text,
            target_role=target_role,
            jd_text=jd_text,
        )
        ai_result = AIService.generate_structured_json(prompt)

        if ai_result:
            result = ai_result["content"]
            result["meta"] = ai_result["meta"]
            return result

        return ResumeOptimizationService._fallback_resume_analysis(resume_text, target_role)

    @staticmethod
    def _fallback_resume_analysis(resume_text: str, target_role: str) -> dict[str, Any]:
        """
        本地兜底分析。
        """

        score = 72
        lowered_text = resume_text.lower()

        if "项目" not in resume_text:
            score -= 10
        if "python" in lowered_text or "java" in lowered_text or "flask" in lowered_text:
            score += 6
        if "负责" in resume_text and "结果" in resume_text:
            score += 4

        score = max(45, min(score, 92))

        return {
            "score": score,
            "issues": [
                {
                    "title": "岗位匹配信息不够集中",
                    "detail": f"当前简历还需要更明确地围绕目标岗位“{target_role}”去突出核心技能和项目经历。",
                },
                {
                    "title": "项目描述偏过程，结果感不够强",
                    "detail": "建议在项目经历里补充你具体负责的内容、解决的问题以及最终产出或效果。",
                },
                {
                    "title": "关键词覆盖还可以继续加强",
                    "detail": "如果目标岗位强调技术栈或业务场景，建议在简历中更自然地体现这些关键词。",
                },
            ],
            "suggestions": [
                "把最贴近目标岗位的项目放在更靠前的位置，并强化岗位相关关键词。",
                "每段项目经历尽量写成“背景-职责-动作-结果”的结构，而不是只罗列做过的事情。",
                "如果有实习、竞赛、课程设计等经历，可以优先保留与目标岗位最相关的内容。",
            ],
            "optimized_project_descriptions": [
                {
                    "original_hint": "现有项目描述偏概括，缺少岗位导向。",
                    "optimized_version": "负责项目核心模块的需求拆解与功能实现，围绕目标岗位所需的技术能力完成接口开发、数据处理或系统优化，并通过持续排查问题和迭代改进提升项目可用性与稳定性。",
                }
            ],
            "summary": "这份简历目前最需要提升的是：围绕目标岗位重新组织项目描述，让能力、职责和结果表达得更清楚。",
            "meta": {
                "source": "fallback",
                "model": "local-rules",
            },
        }
