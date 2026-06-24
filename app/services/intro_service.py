"""
自我介绍生成服务。
"""

from typing import Any

from app.prompts.intro_generation import build_intro_generation_prompt
from app.services.ai_service import AIService


class IntroGenerationService:
    """
    自我介绍生成核心业务服务。
    """

    @staticmethod
    def generate(
        major: str,
        education: str,
        project_experience: str,
        target_role: str,
    ) -> dict[str, Any]:
        """
        生成自我介绍。
        """

        prompt = build_intro_generation_prompt(
            major=major,
            education=education,
            project_experience=project_experience,
            target_role=target_role,
        )
        ai_result = AIService.generate_structured_json(prompt)

        if ai_result:
            result = ai_result["content"]
            result["meta"] = ai_result["meta"]
            return result

        return IntroGenerationService._fallback_intro(
            major=major,
            education=education,
            project_experience=project_experience,
            target_role=target_role,
        )

    @staticmethod
    def _fallback_intro(
        major: str,
        education: str,
        project_experience: str,
        target_role: str,
    ) -> dict[str, Any]:
        """
        当远程 AI 不可用时，返回本地可测试版本。
        """

        project_summary = project_experience.replace("\n", " ").strip()
        short_project_summary = project_summary[:90] + "..." if len(project_summary) > 90 else project_summary

        intro_30s = (
            f"您好，我是{education}，专业是{major}，目前主要在准备{target_role}方向。"
            f"我有相关项目实践，尤其在{short_project_summary or '项目落地与问题解决'}方面积累了一些经验，"
            "希望能把自己的学习能力和执行能力带到团队中。"
        )

        intro_1m = (
            f"您好，我是{education}，专业是{major}。我目前的求职方向是{target_role}。"
            f"在学习和项目实践过程中，我重点积累了与目标岗位相关的经验，比如{short_project_summary or '独立完成项目功能拆解与实现'}。"
            "我比较重视把技术能力和实际业务场景结合起来，同时也会主动复盘问题、补齐短板。"
            "如果有机会加入团队，我希望能够尽快熟悉业务，在实践中持续成长并创造稳定价值。"
        )

        intro_3m = (
            f"您好，我是{education}，专业是{major}，目前主要在准备{target_role}相关岗位。"
            "我在求职准备过程中，会有意识地把自己的学习经历、项目实践和目标岗位要求做匹配。"
            f"从项目经历来看，我参与或完成过这样的内容：{project_summary or '围绕目标方向做过较完整的项目训练'}。"
            "这些经历让我逐渐形成了两个优势：第一，我能比较快地理解需求并拆解任务；第二，我会主动把问题复盘清楚，而不是只停留在功能完成层面。"
            "我也知道自己作为应届候选人，还有很多需要在真实业务环境中继续提升的地方，所以我会特别重视学习速度、沟通反馈和执行稳定性。"
            "如果能够进入岗位，我希望先尽快补齐业务理解和团队协作方式，再持续强化与目标岗位最相关的核心能力，让自己尽快从学习者变成真正能承担任务的人。"
        )

        return {
            "intro_30s": intro_30s,
            "intro_1m": intro_1m,
            "intro_3m": intro_3m,
            "speaking_tips": [
                "先说身份和求职方向，再说项目亮点，最后落到岗位匹配度。",
                "语速不要太快，每一句尽量只表达一个重点。",
                "讲项目时优先突出你做了什么、解决了什么问题、带来了什么结果。",
            ],
            "highlight_keywords": [major, education, target_role, "项目实践"],
            "summary": "这份自我介绍的核心定位是：围绕目标岗位，突出项目实践、学习能力和岗位匹配度。",
            "meta": {
                "source": "fallback",
                "model": "local-rules",
            },
        }
