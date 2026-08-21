export type QuoteStatus = "PENDING_REVIEW" | "CONFIRMED";

export interface QuoteData {
  customer_name: string | null;
  product_name: string | null;
  specification: string | null;
  material: string | null;
  length: string | null;
  height: string | null;
  quantity: string | null;
  unit_price: string | null;
  customer_total_price: string | null;
  delivery_requirement: string | null;
  surface_treatment: string | null;
}

export type QuoteFormData = Record<keyof QuoteData, string>;

export interface AmountAnomaly {
  type: string;
  message: string;
  customer_total_price: string;
  calculated_total_price: string;
  difference: string;
}

export interface QuoteResponse {
  id: number;
  raw_text: string;
  ai_result: QuoteData;
  confirmed_result: QuoteData | null;
  calculated_total_price: string | null;
  customer_total_price: string | null;
  missing_fields: Array<keyof QuoteData>;
  anomalies: AmountAnomaly[];
  status: QuoteStatus;
  created_at: string;
  updated_at: string;
  confirmed_at: string | null;
}

export interface QuoteListResponse {
  items: QuoteResponse[];
  total: number;
  limit: number;
  offset: number;
}

export interface ApiErrorPayload {
  error?: {
    code?: string;
    message?: string;
  };
  detail?: Array<{ msg?: string }> | string;
}
