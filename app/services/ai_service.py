"""
AI 服务层。

这一层负责统一屏蔽不同模型厂商的差异：
1. 默认优先走 DeepSeek
2. 兼容 OpenAI 风格接口
3. 当本地未配置 API Key 时，返回可测试的兜底结果
"""

import json
from typing import Any
from urllib import error, request

from flask import current_app


class AIService:
    """
    统一 AI 调用服务。
    """

    @staticmethod
    def _build_headers(api_key: str) -> dict[str, str]:
        """
        生成通用请求头。
        """

        return {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        }

    @staticmethod
    def _call_chat_completion(base_url: str, api_key: str, model: str, prompt: str) -> dict[str, Any]:
        """
        调用 OpenAI 兼容的 Chat Completions 接口。
        """

        payload = {
            "model": model,
            "messages": [
                {
                    "role": "system",
                    "content": "你必须输出合法 JSON，不能输出代码块。",
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.3,
            "max_tokens": 1800,
            "stream": False,
        }

        # DeepSeek 官方文档当前推荐：
        # 1. 结构化输出场景开启 json_object
        # 2. 提取型任务可以关闭 thinking，减少额外推理开销与响应时间
        if "deepseek.com" in base_url:
            payload["thinking"] = {"type": "disabled"}
            payload["reasoning_effort"] = "high"

        endpoint = f"{base_url.rstrip('/')}/chat/completions"
        req = request.Request(
            endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers=AIService._build_headers(api_key),
            method="POST",
        )

        with request.urlopen(req, timeout=45) as response:
            return json.loads(response.read().decode("utf-8"))

    @staticmethod
    def _try_provider(base_url: str, api_key: str, model: str, source_name: str, prompt: str) -> dict[str, Any]:
        """
        尝试调用单个 AI 提供方，并统一处理异常。
        """

        response_payload = AIService._call_chat_completion(
            base_url=base_url,
            api_key=api_key,
            model=model,
            prompt=prompt,
        )
        raw_content = response_payload["choices"][0]["message"]["content"]
        return {
            "content": json.loads(raw_content),
            "meta": {
                "source": source_name,
                "model": model,
            },
        }

    @staticmethod
    def generate_structured_json(prompt: str) -> dict[str, Any]:
        """
        返回结构化 JSON 结果。
        """

        provider = current_app.config["AI_PROVIDER"].strip().lower()
        deepseek_api_key = current_app.config["DEEPSEEK_API_KEY"].strip()
        openai_api_key = current_app.config["OPENAI_API_KEY"].strip()
        provider_attempts: list[tuple[str, str, str, str]] = []

        if provider == "deepseek" and deepseek_api_key:
            provider_attempts.append(
                (
                    current_app.config["DEEPSEEK_BASE_URL"],
                    deepseek_api_key,
                    current_app.config["DEEPSEEK_MODEL"],
                    "deepseek",
                )
            )

        if openai_api_key:
            provider_attempts.append(
                (
                    current_app.config["OPENAI_BASE_URL"],
                    openai_api_key,
                    "gpt-4o-mini",
                    "openai-compatible",
                )
            )

        if provider != "deepseek" and deepseek_api_key:
            provider_attempts.append(
                (
                    current_app.config["DEEPSEEK_BASE_URL"],
                    deepseek_api_key,
                    current_app.config["DEEPSEEK_MODEL"],
                    "deepseek",
                )
            )

        for base_url, api_key, model, source_name in provider_attempts:
            try:
                return AIService._try_provider(
                    base_url=base_url,
                    api_key=api_key,
                    model=model,
                    source_name=source_name,
                    prompt=prompt,
                )
            except error.HTTPError as http_error:
                current_app.logger.warning(
                    "AI provider request failed with HTTPError",
                    extra={
                        "source": source_name,
                        "status_code": getattr(http_error, "code", None),
                        "reason": getattr(http_error, "reason", ""),
                    },
                )
                continue
            except (error.URLError, KeyError, IndexError, json.JSONDecodeError, TimeoutError) as request_error:
                current_app.logger.warning(
                    "AI provider request failed",
                    extra={
                        "source": source_name,
                        "error_type": type(request_error).__name__,
                    },
                )
                continue

        return {}
