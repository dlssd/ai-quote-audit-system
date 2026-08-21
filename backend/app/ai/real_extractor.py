from __future__ import annotations

import json
import re
from typing import Any

import httpx
from pydantic import ValidationError

from app.ai.base import AIExtractor
from app.core.config import AISettings
from app.core.exceptions import (
    AIConfigurationError,
    AIEmptyResponseError,
    AIHTTPError,
    AIInvalidJSONError,
    AIRequestError,
    AISchemaValidationError,
    AITimeoutError,
)
from app.schemas.quote import QuoteData


SYSTEM_PROMPT = """你是企业报价信息提取器。
你的唯一任务是从客户原始报价文本中提取明确存在的信息。

严格遵守：
1. 禁止猜测。
2. 禁止根据行业常识补全。
3. 文本没有明确提供的字段必须返回 null。
4. 不确定的信息返回 null。
5. 不负责计算数量 × 单价。
6. 不判断金额是否正确。
7. 不修改客户提供的信息。
8. 只负责事实提取。
9. 输出必须符合指定数据结构。

提取字段：customer_name、product_name、specification、material、length、height、
quantity、unit_price、customer_total_price、delivery_requirement、surface_treatment。
length 和 height 的单位为 mm；只有原文明确给出尺寸含义时才提取。
只返回 JSON，不要返回解释、注释或计算结果。"""


class RealAIExtractor(AIExtractor):
    """OpenAI-compatible structured-output extractor.

    This class only extracts facts. Calculated totals, missing fields, and
    anomalies remain the responsibility of the existing Python service layer.
    """

    def __init__(
        self,
        settings: AISettings,
        client: httpx.Client | None = None,
        timeout_seconds: float = 30.0,
    ) -> None:
        self.settings = settings
        self.client = client or httpx.Client(timeout=timeout_seconds)

    def extract(self, raw_text: str) -> QuoteData:
        self._validate_configuration()
        response = self._send_request(raw_text, structured_output=True)
        if response.status_code in (400, 422):
            response = self._send_request(raw_text, structured_output=False)
        try:
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise AIHTTPError(exc.response.status_code) from exc

        content = self._extract_content(response)
        parsed = self._parse_json(content)
        try:
            return QuoteData.model_validate(parsed)
        except ValidationError as exc:
            raise AISchemaValidationError() from exc

    def _send_request(self, raw_text: str, structured_output: bool) -> httpx.Response:
        try:
            return self.client.post(
                self._endpoint(),
                headers={
                    "Authorization": f"Bearer {self.settings.api_key}",
                    "Content-Type": "application/json",
                },
                json=self._request_payload(raw_text, structured_output),
            )
        except httpx.TimeoutException as exc:
            raise AITimeoutError() from exc
        except httpx.RequestError as exc:
            raise AIRequestError() from exc

    def _validate_configuration(self) -> None:
        if not self.settings.api_key:
            raise AIConfigurationError("Real 模式缺少 AI_API_KEY")
        if not self.settings.base_url:
            raise AIConfigurationError("Real 模式缺少 AI_BASE_URL")
        if not self.settings.model:
            raise AIConfigurationError("Real 模式缺少 AI_MODEL")

    def _endpoint(self) -> str:
        base_url = self.settings.base_url.rstrip("/")
        if base_url.endswith("/chat/completions"):
            return base_url
        return f"{base_url}/chat/completions"

    def _request_payload(self, raw_text: str, structured_output: bool) -> dict[str, Any]:
        schema = QuoteData.model_json_schema()
        schema["additionalProperties"] = False
        schema["required"] = list(QuoteData.model_fields.keys())
        payload: dict[str, Any] = {
            "model": self.settings.model,
            "temperature": 0,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": raw_text},
            ],
        }
        if structured_output:
            payload["response_format"] = {
                "type": "json_schema",
                "json_schema": {
                    "name": "quote_extraction",
                    "strict": True,
                    "schema": schema,
                },
            }
        return payload

    @staticmethod
    def _extract_content(response: httpx.Response) -> str | dict[str, Any]:
        try:
            payload = response.json()
        except (json.JSONDecodeError, ValueError) as exc:
            raise AIInvalidJSONError() from exc

        try:
            message = payload["choices"][0]["message"]
        except (KeyError, IndexError, TypeError) as exc:
            raise AIEmptyResponseError() from exc

        parsed = message.get("parsed") if isinstance(message, dict) else None
        if isinstance(parsed, dict):
            return parsed

        content = message.get("content") if isinstance(message, dict) else None
        if not isinstance(content, str) or not content.strip():
            raise AIEmptyResponseError()
        return content.strip()

    @staticmethod
    def _parse_json(content: str | dict[str, Any]) -> dict[str, Any]:
        if isinstance(content, dict):
            return content
        code_block = re.fullmatch(
            r"\s*```(?:json)?\s*(.*?)\s*```\s*",
            content,
            flags=re.DOTALL | re.IGNORECASE,
        )
        if code_block:
            content = code_block.group(1)
        try:
            parsed = json.loads(content)
        except json.JSONDecodeError as exc:
            raise AIInvalidJSONError() from exc
        if not isinstance(parsed, dict):
            raise AISchemaValidationError()
        return parsed
