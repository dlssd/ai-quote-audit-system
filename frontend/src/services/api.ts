import type {
  ApiErrorPayload,
  QuoteData,
  QuoteListResponse,
  QuoteResponse,
} from "../types/quote";

const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000"
).replace(/\/$/, "");

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        ...options?.headers,
      },
    });
  } catch {
    throw new Error("无法连接后端服务，请确认 FastAPI 已启动。");
  }

  if (!response.ok) {
    let payload: ApiErrorPayload | null = null;
    try {
      payload = (await response.json()) as ApiErrorPayload;
    } catch {
      // Fall back to the status-based message below.
    }
    const validationMessage = Array.isArray(payload?.detail)
      ? payload.detail[0]?.msg
      : payload?.detail;
    throw new Error(
      payload?.error?.message || validationMessage || `请求失败（${response.status}）`,
    );
  }

  return (await response.json()) as T;
}

export function analyzeQuote(rawText: string): Promise<QuoteResponse> {
  return request<QuoteResponse>("/api/quotes/analyze", {
    method: "POST",
    body: JSON.stringify({ raw_text: rawText }),
  });
}

export function confirmQuote(id: number, confirmedResult: QuoteData): Promise<QuoteResponse> {
  return request<QuoteResponse>(`/api/quotes/${id}/confirm`, {
    method: "PUT",
    body: JSON.stringify({ confirmed_result: confirmedResult }),
  });
}

export function listQuotes(): Promise<QuoteListResponse> {
  return request<QuoteListResponse>("/api/quotes?limit=20&offset=0");
}
