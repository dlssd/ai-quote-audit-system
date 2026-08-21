class AppError(Exception):
    def __init__(self, code: str, message: str, status_code: int) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code


class QuoteNotFoundError(AppError):
    def __init__(self, quote_id: int) -> None:
        super().__init__("QUOTE_NOT_FOUND", f"报价记录 {quote_id} 不存在", 404)


class InvalidQuoteStatusError(AppError):
    def __init__(self) -> None:
        super().__init__("INVALID_QUOTE_STATUS", "只有待复核记录可以确认", 409)


class DatabaseError(AppError):
    def __init__(self) -> None:
        super().__init__("DATABASE_ERROR", "数据库操作失败", 500)


class AIConfigurationError(AppError):
    def __init__(self, message: str) -> None:
        super().__init__("AI_CONFIGURATION_ERROR", message, 503)


class AIRequestError(AppError):
    def __init__(self, message: str = "无法连接 AI 服务，请稍后重试") -> None:
        super().__init__("AI_REQUEST_FAILED", message, 502)


class AITimeoutError(AppError):
    def __init__(self) -> None:
        super().__init__("AI_REQUEST_TIMEOUT", "AI 服务请求超时，请稍后重试", 504)


class AIHTTPError(AppError):
    def __init__(self, status_code: int) -> None:
        super().__init__(
            "AI_HTTP_ERROR",
            f"AI 服务返回 HTTP {status_code} 错误",
            502,
        )


class AIEmptyResponseError(AppError):
    def __init__(self) -> None:
        super().__init__("AI_EMPTY_RESPONSE", "AI 服务返回了空内容", 502)


class AIInvalidJSONError(AppError):
    def __init__(self) -> None:
        super().__init__("AI_INVALID_JSON", "AI 返回内容不是合法 JSON", 502)


class AISchemaValidationError(AppError):
    def __init__(self) -> None:
        super().__init__(
            "AI_SCHEMA_VALIDATION_FAILED",
            "AI 返回的数据不符合报价字段要求",
            502,
        )


class FileAnalysisError(AppError):
    def __init__(self, code: str, message: str, status_code: int = 422) -> None:
        super().__init__(code, message, status_code)
