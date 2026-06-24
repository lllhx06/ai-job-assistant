"""
面试题生成服务。
"""

from typing import Any

from app.prompts.interview_questions import build_interview_questions_prompt
from app.services.ai_service import AIService


class InterviewQuestionService:
    """
    面试题生成核心服务。
    """

    @staticmethod
    def generate(role_name: str, jd_text: str = "") -> dict[str, Any]:
        """
        生成面试题。
        """

        prompt = build_interview_questions_prompt(role_name=role_name, jd_text=jd_text)
        ai_result = AIService.generate_structured_json(prompt)

        if ai_result:
            result = ai_result["content"]
            result["meta"] = ai_result["meta"]
            return result

        return InterviewQuestionService._fallback_questions(role_name, jd_text)

    @staticmethod
    def _fallback_questions(role_name: str, jd_text: str = "") -> dict[str, Any]:
        """
        当远程 AI 不可用时，生成本地可测试版本。
        """

        if "python" in role_name.lower():
            base_questions = [
                {
                    "category": "基础能力",
                    "questions": [
                        {
                            "question": "请你介绍一下 Flask 项目中常见的请求处理流程。",
                            "answer": "可以从路由匹配、视图函数处理、业务逻辑、数据库交互和响应返回几个环节来回答。",
                            "follow_up": "如果接口性能变慢，你会先从哪些地方排查？",
                        },
                        {
                            "question": "MySQL 和 Redis 在项目里通常分别承担什么角色？",
                            "answer": "MySQL 负责持久化业务数据，Redis 更适合缓存、会话、热点数据或高频临时状态。",
                            "follow_up": "什么场景下你会优先考虑把数据放进 Redis？",
                        },
                    ],
                },
                {
                    "category": "项目实战",
                    "questions": [
                        {
                            "question": "请介绍一个你做过的后端项目，以及你在其中负责的部分。",
                            "answer": "建议从项目背景、自己负责的模块、遇到的问题、解决思路和最终结果来展开。",
                            "follow_up": "如果让你重做一次，这个项目你最想优化哪一部分？",
                        },
                        {
                            "question": "你在接口联调或 Bug 排查时通常是怎么定位问题的？",
                            "answer": "可以从复现问题、看日志、检查请求参数、排查数据库和接口返回链路来讲。",
                            "follow_up": "有没有一次让你印象很深的排错经历？",
                        },
                    ],
                },
            ]
        else:
            base_questions = [
                {
                    "category": "基础能力",
                    "questions": [
                        {
                            "question": f"你为什么想应聘 {role_name} 这个岗位？",
                            "answer": "建议从岗位方向、个人兴趣、已有能力积累和未来成长目标来回答。",
                            "follow_up": "你觉得自己和这个岗位最匹配的地方是什么？",
                        },
                        {
                            "question": "你认为这个岗位最重要的核心能力是什么？",
                            "answer": "可以结合岗位职责拆成专业能力、项目经验、沟通协作和学习能力几个层面来回答。",
                            "follow_up": "你目前最需要补齐的是哪一部分？",
                        },
                    ],
                },
                {
                    "category": "项目实战",
                    "questions": [
                        {
                            "question": "请介绍一个最能代表你能力的项目经历。",
                            "answer": "建议从背景、目标、你的职责、结果和复盘五个角度展开。",
                            "follow_up": "如果让你继续迭代这个项目，你会优先优化什么？",
                        },
                        {
                            "question": "你在项目中遇到困难时通常怎么解决？",
                            "answer": "可以体现你的问题拆解能力、资料检索能力、沟通协作意识和复盘习惯。",
                            "follow_up": "有没有一次你从失败中反而收获很多的经历？",
                        },
                    ],
                },
            ]

        return {
            "role_name": role_name,
            "question_groups": [
                *base_questions,
                {
                    "category": "综合表达",
                    "questions": [
                        {
                            "question": "如果面试官认为你经验不足，你会怎么回应？",
                            "answer": "可以承认当前经验阶段，同时强调学习速度、项目实践基础和对岗位的准备深度。",
                            "follow_up": "你会怎么证明自己能快速上手？",
                        },
                        {
                            "question": "你还有什么想补充说明的吗？",
                            "answer": "可以补充岗位匹配度、学习态度、对团队的期待，以及你愿意快速成长的意愿。",
                            "follow_up": "如果让你用一句话总结自己，你会怎么说？",
                        },
                    ],
                },
            ],
            "prep_tips": [
                "回答问题时尽量用“背景-行动-结果”结构，不要只给结论。",
                "遇到项目题时，优先突出你个人负责的部分，而不是泛泛介绍项目整体。",
                "准备每道题时，顺便想一层面试官可能的追问，表达会更从容。",
            ],
            "summary": f"{role_name} 的面试准备重点通常是：基础能力要讲清楚，项目经历要讲具体，表达逻辑要稳定。",
            "meta": {
                "source": "fallback",
                "model": "local-rules",
            },
        }
