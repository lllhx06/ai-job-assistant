"""
岗位 JD 分析服务。
"""

from collections import Counter
from typing import Any

from app.prompts.jd_analysis import build_jd_analysis_prompt
from app.services.ai_service import AIService


class JDAnalysisService:
    """
    岗位 JD 分析核心业务服务。
    """

    KEYWORD_LIBRARY = {
        "Python": ["python", "flask", "django", "pandas", "numpy"],
        "Java": ["java", "spring", "jvm", "springboot", "mybatis"],
        "前端开发": ["javascript", "html", "css", "vue", "react", "typescript"],
        "数据分析": ["sql", "excel", "bi", "tableau", "power bi", "数据分析"],
        "算法能力": ["算法", "数据结构", "leetcode", "复杂度"],
        "沟通协作": ["沟通", "协作", "跨团队", "表达", "推进"],
        "项目经验": ["项目", "实习", "落地", "经验", "业务"],
        "数据库": ["mysql", "redis", "postgresql", "数据库"],
        "后端工程": ["接口", "api", "服务端", "微服务", "后端"],
    }

    @staticmethod
    def analyze(jd_text: str) -> dict[str, Any]:
        """
        对岗位 JD 进行分析。
        """

        prompt = build_jd_analysis_prompt(jd_text)
        ai_result = AIService.generate_structured_json(prompt)

        if ai_result:
            result = ai_result["content"]
            result["meta"] = ai_result["meta"]
            return result

        return JDAnalysisService._fallback_analysis(jd_text)

    @staticmethod
    def _fallback_analysis(jd_text: str) -> dict[str, Any]:
        """
        当未配置 API Key 或 AI 返回异常时，使用本地规则生成可测试结果。
        """

        lowered_text = jd_text.lower()
        matched_skills = []

        for skill_name, keywords in JDAnalysisService.KEYWORD_LIBRARY.items():
            if any(keyword in lowered_text for keyword in keywords):
                matched_skills.append(skill_name)

        if not matched_skills:
            matched_skills = ["岗位理解", "表达沟通", "项目梳理", "基础技能"]

        top_skills = matched_skills[:4]
        keyword_counter = Counter(matched_skills)

        return {
            "core_skills": top_skills,
            "interview_focus": [
                {
                    "topic": "项目经历与岗位匹配度",
                    "reason": "面试官通常会先判断你的经历是否真正贴近 JD 需求。",
                },
                {
                    "topic": "核心技能的实际掌握程度",
                    "reason": "JD 中出现频率高的技能，往往会成为重点追问对象。",
                },
                {
                    "topic": "表达与问题拆解能力",
                    "reason": "应届生岗位通常会同时考察潜力、沟通能力和学习能力。",
                },
            ],
            "learning_path": [
                {
                    "stage": "第一阶段",
                    "goal": "先搞清岗位核心要求",
                    "tasks": ["把 JD 中高频关键词整理出来", "把已有项目经历映射到岗位要求"],
                },
                {
                    "stage": "第二阶段",
                    "goal": "补齐最关键技能短板",
                    "tasks": ["围绕前 2 个核心技能做定向学习", "准备对应项目案例和面试表达"],
                },
                {
                    "stage": "第三阶段",
                    "goal": "完成面试表达训练",
                    "tasks": ["准备自我介绍", "整理常见问答与追问", "进行模拟面试"],
                },
            ],
            "skill_priority": [
                {
                    "skill": skill_name,
                    "priority": "高" if index == 0 else "中" if index == 1 else "中" if index == 2 else "低",
                    "reason": f"该能力在当前 JD 关键词中出现或被隐含强调，建议优先准备。匹配次数：{keyword_counter.get(skill_name, 1)}",
                }
                for index, skill_name in enumerate(top_skills)
            ],
            "summary": "这个岗位最看重候选人是否具备与目标业务高度匹配的核心技能，并能清楚讲出项目实践。",
            "meta": {
                "source": "fallback",
                "model": "local-rules",
            },
        }
