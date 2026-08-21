import type { QuoteData, QuoteFormData } from "../types/quote";

export const fieldLabels: Record<keyof QuoteData, string> = {
  customer_name: "客户名称",
  product_name: "产品名称",
  specification: "规格",
  material: "材质",
  length: "长度",
  height: "高度",
  quantity: "数量",
  unit_price: "单价",
  customer_total_price: "客户填写金额",
  delivery_requirement: "交货要求",
  surface_treatment: "表面处理",
};

export const quoteFields = Object.keys(fieldLabels) as Array<keyof QuoteData>;

export const numericFields = new Set<keyof QuoteData>([
  "length",
  "height",
  "quantity",
  "unit_price",
  "customer_total_price",
]);

export function toFormData(data: QuoteData): QuoteFormData {
  return Object.fromEntries(
    quoteFields.map((field) => [field, data[field] ?? ""]),
  ) as QuoteFormData;
}

export function toApiData(data: QuoteFormData): QuoteData {
  return Object.fromEntries(
    quoteFields.map((field) => [field, data[field].trim() || null]),
  ) as unknown as QuoteData;
}

export function formatMoney(value: string | null): string {
  if (value === null || value === "") return "—";
  const number = Number(value);
  if (!Number.isFinite(number)) return value;
  return `¥${new Intl.NumberFormat("zh-CN", {
    minimumFractionDigits: Number.isInteger(number) ? 0 : 2,
    maximumFractionDigits: 2,
  }).format(number)}`;
}

export function formatDate(value: string): string {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return new Intl.DateTimeFormat("zh-CN", {
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  }).format(date);
}
