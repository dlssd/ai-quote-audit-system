import type { QuoteResponse } from "../types/quote";
import { formatDate, formatMoney } from "../utils/quote";

interface RecentQuotesProps {
  quotes: QuoteResponse[];
  loading: boolean;
  error: string | null;
}

const statusText = {
  PENDING_REVIEW: "待审核",
  CONFIRMED: "已确认",
} as const;

export function RecentQuotes({ quotes, loading, error }: RecentQuotesProps) {
  return (
    <section className="panel records-panel" aria-labelledby="records-title">
      <div className="section-heading">
        <div>
          <span className="eyebrow">审核台账</span>
          <h2 id="records-title">最近审核记录</h2>
          <p>展示最近 20 条报价审核记录。</p>
        </div>
      </div>
      {loading ? (
        <div className="empty-state">正在加载审核记录…</div>
      ) : error ? (
        <div className="inline-error" role="alert">{error}</div>
      ) : quotes.length === 0 ? (
        <div className="empty-state">暂无审核记录</div>
      ) : (
        <div className="table-wrap">
          <table>
            <thead><tr><th>客户</th><th>产品</th><th>客户金额</th><th>程序金额</th><th>状态</th><th>创建时间</th></tr></thead>
            <tbody>
              {quotes.map((quote) => {
                const result = quote.confirmed_result ?? quote.ai_result;
                return (
                  <tr key={quote.id}>
                    <td>{result.customer_name || "—"}</td>
                    <td>{result.product_name || "—"}</td>
                    <td>{formatMoney(quote.customer_total_price)}</td>
                    <td>{formatMoney(quote.calculated_total_price)}</td>
                    <td><span className={`record-status ${quote.status === "CONFIRMED" ? "confirmed" : "pending"}`}>{statusText[quote.status]}</span></td>
                    <td>{formatDate(quote.created_at)}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
