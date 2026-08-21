import json

import httpx
import pytest
from fastapi.testclient import TestClient

from app.ai.real_extractor import RealAIExtractor
from app.core.config import AISettings
from app.core.exceptions import (
    AIConfigurationError,
    AIInvalidJSONError,
    AIRequestError,
    AISchemaValidationError,
)
from app.main import create_app


def _settings(api_key: str = "test-key") -> AISettings:
    return AISettings(
        mode="real",
        api_key=api_key,
        base_url="https://ai.example.test/v1",
        model="test-model",
    )


def _quote_payload(**changes) -> dict:
    payload = {
        "customer_name": "测试客户",
        "product_name": "护栏",
        "specification": "1800mm × 1200mm",
        "material": "304不锈钢",
        "length": 1800,
        "height": 1200,
        "quantity": 20,
        "unit_price": 380,
        "customer_total_price": 7600,
        "delivery_requirement": "本月底完成",
        "surface_treatment": "黑色喷涂",
    }
    payload.update(changes)
    return payload


def _extractor_with_response(content: object) -> RealAIExtractor:
    def handler(request: httpx.Request) -> httpx.Response:
        request_payload = json.loads(request.content)
        assert request.url == "https://ai.example.test/v1/chat/completions"
        assert request.headers["authorization"] == "Bearer test-key"
        assert request_payload["response_format"]["type"] == "json_schema"
        assert "calculated_total_price" not in request_payload["response_format"]["json_schema"]["schema"]["properties"]
        return httpx.Response(
            200,
            request=request,
            json={"choices": [{"message": {"content": content}}]},
        )

    return RealAIExtractor(
        _settings(),
        client=httpx.Client(transport=httpx.MockTransport(handler)),
    )


def test_accepts_valid_structured_output() -> None:
    result = _extractor_with_response(json.dumps(_quote_payload(), ensure_ascii=False)).extract(
        "客户原始文本"
    )
    assert result.customer_name == "测试客户"
    assert str(result.quantity) == "20"
    assert str(result.unit_price) == "380"


def test_preserves_missing_fields_as_null() -> None:
    result = _extractor_with_response(
        json.dumps(
            _quote_payload(unit_price=None, customer_total_price=None),
            ensure_ascii=False,
        )
    ).extract("未提供单价和总金额")
    assert result.unit_price is None
    assert result.customer_total_price is None


def test_accepts_markdown_json_code_block() -> None:
    content = f"```json\n{json.dumps(_quote_payload(), ensure_ascii=False)}\n```"
    result = _extractor_with_response(content).extract("客户原始文本")
    assert result.product_name == "护栏"


def test_retries_with_strict_json_when_structured_output_is_unsupported() -> None:
    request_count = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal request_count
        request_count += 1
        payload = json.loads(request.content)
        if request_count == 1:
            assert payload["response_format"]["type"] == "json_schema"
            return httpx.Response(400, request=request, json={"error": "unsupported"})
        assert "response_format" not in payload
        return httpx.Response(
            200,
            request=request,
            json={
                "choices": [
                    {"message": {"content": json.dumps(_quote_payload(), ensure_ascii=False)}}
                ]
            },
        )

    extractor = RealAIExtractor(
        _settings(),
        client=httpx.Client(transport=httpx.MockTransport(handler)),
    )
    result = extractor.extract("客户原始文本")
    assert result.customer_name == "测试客户"
    assert request_count == 2


def test_rejects_invalid_json() -> None:
    with pytest.raises(AIInvalidJSONError):
        _extractor_with_response("这不是 JSON").extract("客户原始文本")


def test_converts_network_failure_to_ai_request_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("connection failed", request=request)

    extractor = RealAIExtractor(
        _settings(),
        client=httpx.Client(transport=httpx.MockTransport(handler)),
    )
    with pytest.raises(AIRequestError):
        extractor.extract("客户原始文本")


def test_rejects_pydantic_field_type_error() -> None:
    invalid_content = json.dumps(_quote_payload(quantity="二十"), ensure_ascii=False)
    with pytest.raises(AISchemaValidationError):
        _extractor_with_response(invalid_content).extract("客户原始文本")


def test_missing_api_key_returns_clear_api_error_without_startup_failure(tmp_path) -> None:
    extractor = RealAIExtractor(_settings(api_key=""))
    app = create_app(database_path=tmp_path / "test.db", ai_extractor=extractor)
    with TestClient(app) as client:
        response = client.post(
            "/api/quotes/analyze",
            json={"raw_text": "客户：测试客户"},
        )
    assert response.status_code == 503
    assert response.json()["error"] == {
        "code": "AI_CONFIGURATION_ERROR",
        "message": "Real 模式缺少 AI_API_KEY",
        "details": None,
    }


def test_missing_api_key_never_calls_http_client() -> None:
    extractor = RealAIExtractor(_settings(api_key=""))
    with pytest.raises(AIConfigurationError):
        extractor.extract("客户原始文本")
