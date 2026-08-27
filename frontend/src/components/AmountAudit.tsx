import type { QuoteResponse } from "../types/quote";
import { formatMoney } from "../utils/quote";

interface AmountAuditProps {
  quote: QuoteResponse;
  reviewDirty: boolean;
}

export function AmountAudit({ quote, reviewDirty }: AmountAuditProps) {
  const anomaly = quote.anomalies[0];
  const cannotCalculate = quote.calculated_total_price === null;
  const cannotCompare = !cannotCalculate && quote.customer_total_price === null;

  return (
    <section className="amount-card" aria-labelledby="amount-title">
      <div className="amount-heading">
        <div>
          <span className="eyebrow">程序校验</span>
          <h3 id="amount-title">金额审核</h3>
        </div>
        {reviewDirty ? (
          <span className="status-pill neutral">待重新校验</span>
        ) : cannotCalculate ? (
          <span className="status-pill neutral">待补充</span>
        ) : anomaly ? (
          <span className="status-pill danger">金额异常</span>
        ) : cannotCompare ? (
          <span className="status-pill neutral">无法对账</span>
        ) : (
          <span className="status-pill success">校验通过</span>
        )}
      </div>

      {reviewDirty ? (
        <div className="amount-message neutral-message">人工复核内容已修改，请确认保存后由后端重新执行金额计算与异常校验。</div>
      ) : cannotCalculate ? (
        <div className="amount-message neutral-message">暂时无法计算金额，请补充数量和单价。保存后由后端重新计算。</div>
      ) : anomaly ? (
        <div className="amount-message danger-message">⚠ 金额校验异常，请核对数量、单价和客户填写金额。</div>
      ) : cannotCompare ? (
        <div className="amount-message neutral-message">客户填写总金额缺失，暂时无法进行金额对账。</div>
      ) : (
        <div className="amount-message success-message">✓ 金额校验通过</div>
      )}

      <dl className={`amount-values ${reviewDirty ? "stale-values" : ""}`}>
        <div><dt>客户填写金额</dt><dd>{reviewDirty ? "待保存后校验" : formatMoney(quote.customer_total_price)}</dd></div>
        <div><dt>程序计算金额</dt><dd>{reviewDirty ? "待保存后校验" : formatMoney(quote.calculated_total_price)}</dd></div>
        <div>
          <dt>差额</dt>
          <dd className={!reviewDirty && anomaly ? "danger-text" : ""}>
            {reviewDirty ? "待保存后校验" : anomaly ? formatMoney(String(Math.abs(Number(anomaly.difference)))) : "—"}
          </dd>
        </div>
      </dl>
      <p className="audit-note">程序金额由后端根据数量 × 单价计算，前端不参与计算。</p>
    </section>
  );
}
