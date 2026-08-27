import { useEffect, useMemo, useState } from "react";

import type { QuoteData, QuoteResponse } from "../types/quote";
import { fieldLabels, formatDate, formatMoney, quoteFields } from "../utils/quote";

interface RecentQuotesProps {
  quotes: QuoteResponse[];
  loading: boolean;
  error: string | null;
}

type RecordFilter = "all" | "pending" | "confirmed" | "anomaly";

const statusText = {
  PENDING_REVIEW: "待审核",
  CONFIRMED: "已确认",
} as const;

const filters: Array<{ value: RecordFilter; label: string }> = [
  { value: "all", label: "全部" },
  { value: "pending", label: "待审核" },
  { value: "confirmed", label: "已确认" },
  { value: "anomaly", label: "金额异常" },
];

function QuoteDataDetails({ title, data, emptyText }: { title: string; data: QuoteData | null; emptyText: string }) {
  return (
    <section className="detail-section">
      <h4>{title}</h4>
      {data ? (
        <dl className="detail-fields">
          {quoteFields.map((field) => (
            <div key={field}><dt>{fieldLabels[field]}</dt><dd>{data[field] ?? "未提供"}</dd></div>
          ))}
        </dl>
      ) : <p className="detail-empty">{emptyText}</p>}
    </section>
  );
}

function QuoteDetail({ quote, onClose }: { quote: QuoteResponse; onClose: () => void }) {
  const anomaly = quote.anomalies[0];

  useEffect(() => {
    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape") onClose();
    }
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [onClose]);

  return (
    <div className="detail-overlay" role="presentation" onMouseDown={(event) => { if (event.target === event.currentTarget) onClose(); }}>
      <article className="detail-modal" role="dialog" aria-modal="true" aria-labelledby="quote-detail-title">
        <header className="detail-header">
          <div><span className="eyebrow">审核记录 #{quote.id}</span><h3 id="quote-detail-title">报价审核详情</h3></div>
          <button type="button" onClick={onClose} aria-label="关闭审核详情">×</button>
        </header>

        <div className="detail-body">
          <section className="detail-summary">
            <div><span>审核状态</span><strong className={quote.status === "CONFIRMED" ? "confirmed-text" : "pending-text"}>{statusText[quote.status]}</strong></div>
            <div><span>客户填写金额</span><strong>{formatMoney(quote.customer_total_price)}</strong></div>
            <div><span>程序计算金额</span><strong>{formatMoney(quote.calculated_total_price)}</strong></div>
            <div><span>差额</span><strong className={anomaly ? "danger-text" : ""}>{anomaly ? formatMoney(anomaly.difference) : "无"}</strong></div>
          </section>

          <section className="detail-section"><h4>客户原始报价</h4><pre className="raw-text-detail">{quote.raw_text}</pre></section>
          <QuoteDataDetails title="AI 识别结果" data={quote.ai_result} emptyText="无 AI 识别结果" />
          <QuoteDataDetails title="人工确认结果" data={quote.confirmed_result} emptyText="尚未人工确认" />

          <section className="detail-section detail-two-columns">
            <div><h4>缺失字段</h4>{quote.missing_fields.length ? <div className="detail-tags">{quote.missing_fields.map((field) => <span key={field}>{fieldLabels[field]}</span>)}</div> : <p className="detail-empty">无</p>}</div>
            <div><h4>异常信息</h4>{quote.anomalies.length ? <div className="detail-anomalies">{quote.anomalies.map((item, index) => <p key={`${item.type}-${index}`}>{item.message}，差额 {formatMoney(item.difference)}</p>)}</div> : <p className="detail-empty">未发现异常</p>}</div>
          </section>

          <section className="detail-section detail-times">
            <div><span>创建时间</span><strong>{formatDate(quote.created_at)}</strong></div>
            <div><span>更新时间</span><strong>{formatDate(quote.updated_at)}</strong></div>
            <div><span>确认时间</span><strong>{quote.confirmed_at ? formatDate(quote.confirmed_at) : "尚未人工确认"}</strong></div>
          </section>
        </div>
      </article>
    </div>
  );
}

export function RecentQuotes({ quotes, loading, error }: RecentQuotesProps) {
  const [filter, setFilter] = useState<RecordFilter>("all");
  const [selectedQuote, setSelectedQuote] = useState<QuoteResponse | null>(null);

  const counts = useMemo(() => ({
    pending: quotes.filter((quote) => quote.status === "PENDING_REVIEW").length,
    confirmed: quotes.filter((quote) => quote.status === "CONFIRMED").length,
    anomaly: quotes.filter((quote) => quote.anomalies.length > 0).length,
  }), [quotes]);

  const visibleQuotes = useMemo(() => quotes.filter((quote) => {
    if (filter === "pending") return quote.status === "PENDING_REVIEW";
    if (filter === "confirmed") return quote.status === "CONFIRMED";
    if (filter === "anomaly") return quote.anomalies.length > 0;
    return true;
  }), [filter, quotes]);

  return (
    <section className="panel records-panel" aria-labelledby="records-title">
      <div className="records-heading">
        <div><span className="eyebrow">审核台账</span><h2 id="records-title">最近审核记录</h2><p>展示并筛选最近 20 条报价审核记录。</p></div>
        <div className="record-stats" aria-label="审核记录统计">
          <div><span>待审核</span><strong>{counts.pending}</strong></div>
          <div><span>已确认</span><strong>{counts.confirmed}</strong></div>
          <div><span>金额异常</span><strong className={counts.anomaly ? "danger-text" : ""}>{counts.anomaly}</strong></div>
        </div>
      </div>

      <div className="record-filters" aria-label="审核记录筛选">
        {filters.map((item) => <button type="button" key={item.value} className={filter === item.value ? "active" : ""} onClick={() => setFilter(item.value)}>{item.label}</button>)}
      </div>

      {loading ? <div className="empty-state">正在加载审核记录…</div>
        : error ? <div className="inline-error" role="alert">{error}</div>
        : quotes.length === 0 ? <div className="empty-state">暂无审核记录</div>
        : visibleQuotes.length === 0 ? <div className="empty-state">当前筛选条件下暂无审核记录</div>
        : <div className="table-wrap"><table><thead><tr><th>客户</th><th>产品</th><th>客户金额</th><th>程序金额</th><th>状态</th><th>创建时间</th></tr></thead><tbody>
          {visibleQuotes.map((quote) => {
            const result = quote.confirmed_result ?? quote.ai_result;
            return <tr className="clickable-row" tabIndex={0} key={quote.id} onClick={() => setSelectedQuote(quote)} onKeyDown={(event) => { if (event.key === "Enter" || event.key === " ") { event.preventDefault(); setSelectedQuote(quote); } }}>
              <td>{result.customer_name || "—"}</td><td>{result.product_name || "—"}</td><td>{formatMoney(quote.customer_total_price)}</td><td>{formatMoney(quote.calculated_total_price)}</td><td><span className={`record-status ${quote.status === "CONFIRMED" ? "confirmed" : "pending"}`}>{statusText[quote.status]}</span></td><td>{formatDate(quote.created_at)}</td>
            </tr>;
          })}
        </tbody></table></div>}

      {selectedQuote && <QuoteDetail quote={selectedQuote} onClose={() => setSelectedQuote(null)} />}
    </section>
  );
}
