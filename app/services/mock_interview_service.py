"""
模拟面试服务。
"""

from __future__ import annotations

from statistics import mean
from typing import Any

from flask import current_app

from app.prompts.mock_interview import (
    build_mock_interview_follow_up_prompt,
    build_mock_interview_report_prompt,
    build_mock_interview_start_prompt,
)
from app.repositories.mock_interview_repository import MockInterviewSessionRepository
from app.services.ai_service import AIService


class MockInterviewService:
    """
    模拟面试核心业务服务。
    """

    FALLBACK_FOLLOW_UP_LIBRARY = [
        {
            "question": "你刚才提到了相关项目经历。能具体讲一下你在项目里真正负责的模块、做过的关键决策，以及最后产出了什么结果吗？",
            "intent": "考察候选人的项目 ownership 和结果表达能力",
            "evaluation_hint": "希望听到背景、职责、动作和结果，而不是只讲项目名。",
        },
        {
            "question": "如果这个项目在真实业务环境里出现性能或稳定性问题，你会怎么一步一步定位和处理？",
            "intent": "考察问题排查思路和工程化意识",
            "evaluation_hint": "希望听到排查顺序、日志意识、定位方法和改进方案。",
        },
        {
            "question": "如果让你现在复盘这次经历，你觉得自己最需要继续补齐的能力是什么？你准备怎么补？",
            "intent": "考察复盘能力、学习意识和成长空间",
            "evaluation_hint": "希望听到真实短板，以及可执行的提升计划。",
        },
    ]

    KEYWORD_HINTS = {
        "python": "Python 基础、后端接口设计和工程实践",
        "flask": "Flask 请求处理流程、蓝图拆分和接口设计",
        "mysql": "数据建模、索引意识和查询优化",
        "redis": "缓存使用场景、热点数据和性能优化思路",
        "前端": "页面结构、交互逻辑和用户体验思考",
        "沟通": "表达逻辑、协作方式和推进能力",
    }

    @staticmethod
    def start_session(user_id: int, role_name: str, jd_text: str = "") -> dict[str, Any]:
        """
        开始一场新的模拟面试。
        """

        max_rounds = int(current_app.config.get("MOCK_INTERVIEW_MAX_ROUNDS", 3))
        session = MockInterviewSessionRepository.create(
            user_id=user_id,
            role_name=role_name,
            jd_text=jd_text,
            max_rounds=max_rounds,
        )

        first_question_payload = MockInterviewService._generate_first_question(role_name=role_name, jd_text=jd_text)
        conversation = [
            {
                "role": "interviewer",
                "round": 1,
                "content": first_question_payload["question"],
            }
        ]
        session.set_conversation(conversation)
        MockInterviewSessionRepository.save(session)

        return {
            "session_id": session.id,
            "status": session.status,
            "role_name": session.role_name,
            "current_round": session.current_round,
            "max_rounds": session.max_rounds,
            "conversation": conversation,
            "interviewer_message": first_question_payload["question"],
            "question_intent": first_question_payload.get("intent", ""),
            "warmup_tip": first_question_payload.get("warmup_tip", ""),
        }

    @staticmethod
    def reply(user_id: int, session_id: int, answer_text: str) -> tuple[dict[str, Any] | None, str | None, int]:
        """
        提交一轮回答，并决定是否继续追问或结束面试。
        """

        session = MockInterviewSessionRepository.get_by_id(session_id)
        if not session or session.user_id != user_id:
            return None, "未找到对应的模拟面试会话", 404

        if session.status == "completed":
            return None, "本场模拟面试已结束，请直接查看报告", 400

        conversation = session.get_conversation()
        conversation.append(
            {
                "role": "candidate",
                "round": session.current_round,
                "content": answer_text,
            }
        )

        if session.current_round >= session.max_rounds:
            report = MockInterviewService._generate_report(
                role_name=session.role_name,
                jd_text=session.jd_text,
                conversation=conversation,
            )
            session.status = "completed"
            session.set_conversation(conversation)
            session.set_report(report)
            MockInterviewSessionRepository.save(session)

            return (
                {
                    "session_id": session.id,
                    "status": session.status,
                    "current_round": session.current_round,
                    "max_rounds": session.max_rounds,
                    "conversation": conversation,
                    "report_ready": True,
                },
                None,
                200,
            )

        next_round = session.current_round + 1
        follow_up_payload = MockInterviewService._generate_follow_up(
            role_name=session.role_name,
            jd_text=session.jd_text,
            current_round=next_round,
            max_rounds=session.max_rounds,
            conversation=conversation,
        )
        conversation.append(
            {
                "role": "interviewer",
                "round": next_round,
                "content": follow_up_payload["question"],
            }
        )

        session.current_round = next_round
        session.set_conversation(conversation)
        MockInterviewSessionRepository.save(session)

        return (
            {
                "session_id": session.id,
                "status": session.status,
                "current_round": session.current_round,
                "max_rounds": session.max_rounds,
                "conversation": conversation,
                "interviewer_message": follow_up_payload["question"],
                "question_intent": follow_up_payload.get("intent", ""),
                "evaluation_hint": follow_up_payload.get("evaluation_hint", ""),
                "report_ready": False,
            },
            None,
            200,
        )

    @staticmethod
    def get_report(user_id: int, session_id: int) -> tuple[dict[str, Any] | None, str | None, int]:
        """
        获取模拟面试最终报告。
        """

        session = MockInterviewSessionRepository.get_by_id(session_id)
        if not session or session.user_id != user_id:
            return None, "未找到对应的模拟面试会话", 404

        if session.status != "completed":
            return None, "面试还未结束，请先完成本场模拟面试", 400

        report = session.get_report()
        report["role_name"] = session.role_name
        report["session_id"] = session.id
        report["conversation"] = session.get_conversation()
        return report, None, 200

    @staticmethod
    def _generate_first_question(role_name: str, jd_text: str) -> dict[str, Any]:
        """
        生成第一道问题。
        """

        prompt = build_mock_interview_start_prompt(role_name=role_name, jd_text=jd_text)
        ai_result = AIService.generate_structured_json(prompt)

        if ai_result:
            result = ai_result["content"]
            result["meta"] = ai_result["meta"]
            return result

        focus = MockInterviewService._infer_role_focus(role_name=role_name, jd_text=jd_text)
        return {
            "question": f"我们先从自我介绍开始。请你围绕“为什么适合 {role_name}”，结合一个最能代表你的项目经历，做一个 1 分钟左右的回答。",
            "intent": f"先判断候选人对目标岗位的理解，以及是否能把自己的经历和 {focus} 连接起来。",
            "warmup_tip": "建议按“背景-职责-动作-结果-岗位匹配度”来回答。",
            "meta": {
                "source": "fallback",
                "model": "local-rules",
            },
        }

    @staticmethod
    def _generate_follow_up(
        role_name: str,
        jd_text: str,
        current_round: int,
        max_rounds: int,
        conversation: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """
        生成下一轮追问。
        """

        prompt = build_mock_interview_follow_up_prompt(
            role_name=role_name,
            jd_text=jd_text,
            current_round=current_round,
            max_rounds=max_rounds,
            conversation_text=MockInterviewService._conversation_to_text(conversation),
        )
        ai_result = AIService.generate_structured_json(prompt)

        if ai_result:
            result = ai_result["content"]
            result["meta"] = ai_result["meta"]
            return result

        fallback_index = min(current_round - 2, len(MockInterviewService.FALLBACK_FOLLOW_UP_LIBRARY) - 1)
        fallback_question = MockInterviewService.FALLBACK_FOLLOW_UP_LIBRARY[fallback_index].copy()
        fallback_question["meta"] = {
            "source": "fallback",
            "model": "local-rules",
        }
        return fallback_question

    @staticmethod
    def _generate_report(role_name: str, jd_text: str, conversation: list[dict[str, Any]]) -> dict[str, Any]:
        """
        生成最终评估报告。
        """

        prompt = build_mock_interview_report_prompt(
            role_name=role_name,
            jd_text=jd_text,
            conversation_text=MockInterviewService._conversation_to_text(conversation),
        )
        ai_result = AIService.generate_structured_json(prompt)

        if ai_result:
            result = ai_result["content"]
            result["meta"] = ai_result["meta"]
            return result

        candidate_answers = [item["content"] for item in conversation if item.get("role") == "candidate"]
        answer_lengths = [len(answer.strip()) for answer in candidate_answers if answer.strip()]
        average_length = mean(answer_lengths) if answer_lengths else 0
        combined_answer = " ".join(candidate_answers).lower()
        matched_focus = MockInterviewService._infer_role_focus(role_name=role_name, jd_text=jd_text)

        professional_score = 66
        communication_score = 68

        if average_length >= 45:
            professional_score += 8
            communication_score += 6
        if average_length >= 80:
            communication_score += 4
        if any(keyword in combined_answer for keyword in ["项目", "负责", "优化", "排查", "结果"]):
            professional_score += 8
        if any(keyword in combined_answer for keyword in ["首先", "然后", "最后", "因此"]):
            communication_score += 8
        if any(keyword in combined_answer for keyword in ["flask", "python", "mysql", "redis", "接口", "数据库"]):
            professional_score += 6

        professional_score = min(95, professional_score)
        communication_score = min(95, communication_score)
        overall_score = round((professional_score + communication_score) / 2)

        strengths = [
            "能够围绕目标岗位进行基本作答，没有明显跑题。",
            "回答中开始体现项目经历和个人职责意识。",
            f"对 {matched_focus} 方向有一定准备痕迹，说明面试前做过岗位理解。",
        ]

        weaknesses = [
            "部分回答还可以更具体，尤其是动作、结果和数据化证明不够充分。",
            "如果面试官继续深挖项目细节，还需要更稳定地讲出排查过程和取舍思路。",
            "表达层次可以再更清晰一些，尽量减少泛泛而谈。",
        ]

        suggestions = [
            "把每段回答练成“背景-职责-动作-结果-复盘”结构，先把顺序练稳定。",
            "针对项目经历提前准备 2 到 3 个可追问细节，例如性能优化、Bug 排查、协作推进。",
            "每次回答后自查一句：我有没有明确讲出‘我做了什么、为什么这么做、带来了什么结果’。",
        ]

        return {
            "professional_score": professional_score,
            "communication_score": communication_score,
            "overall_score": overall_score,
            "strengths": strengths,
            "weaknesses": weaknesses,
            "suggestions": suggestions,
            "summary": "这场模拟面试已经能看出你的岗位准备方向，但想真正提升通过率，还需要把项目细节和表达结构再打磨得更扎实。",
            "meta": {
                "source": "fallback",
                "model": "local-rules",
            },
        }

    @staticmethod
    def _conversation_to_text(conversation: list[dict[str, Any]]) -> str:
        """
        将对话历史转换成更适合 Prompt 使用的文本。
        """

        lines = []
        for item in conversation:
            role = "面试官" if item.get("role") == "interviewer" else "候选人"
            round_number = item.get("round", "-")
            lines.append(f"第 {round_number} 轮 {role}：{item.get('content', '')}")
        return "\n".join(lines)

    @staticmethod
    def _infer_role_focus(role_name: str, jd_text: str) -> str:
        """
        根据岗位和 JD 推断当前岗位更关注的核心方向。
        """

        lowered_text = f"{role_name} {jd_text}".lower()
        for keyword, focus in MockInterviewService.KEYWORD_HINTS.items():
            if keyword in lowered_text:
                return focus
        return "项目理解、表达逻辑和岗位匹配度"

