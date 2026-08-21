interface QuoteInputProps {
  value: string;
  loading: boolean;
  onChange: (value: string) => void;
  onAnalyze: () => void;
}

export function QuoteInput({ value, loading, onChange, onAnalyze }: QuoteInputProps) {
  return (
    <section className="panel input-panel" aria-labelledby="quote-input-title">
      <div className="section-heading">
        <div>
          <span className="eyebrow">步骤 1</span>
          <h2 id="quote-input-title">客户原始报价输入</h2>
          <p>粘贴客户原文，系统只提取明确提供的信息，不进行猜测。</p>
        </div>
      </div>
      <label className="sr-only" htmlFor="raw-quote">客户原始报价文本</label>
      <textarea
        id="raw-quote"
        value={value}
        onChange={(event) => onChange(event.target.value)}
        placeholder="请粘贴客户报价需求，例如：客户：广东天云工程有限公司……"
        rows={9}
        disabled={loading}
      />
      <div className="input-actions">
        <span>{value.trim().length} 字</span>
        <button className="button primary" type="button" onClick={onAnalyze} disabled={loading || !value.trim()}>
          {loading ? <><span className="spinner" aria-hidden="true" />正在分析…</> : "AI 智能识别"}
        </button>
      </div>
    </section>
  );
}
