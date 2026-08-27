import { useCallback, useEffect, useMemo, useState } from "react";

import { AmountAudit } from "./components/AmountAudit";
import { MissingFieldsAlert } from "./components/MissingFieldsAlert";
import { QuoteInput } from "./components/QuoteInput";
import type { InputMode } from "./components/QuoteInput";
import { RecentQuotes } from "./components/RecentQuotes";
import { ReviewForm } from "./components/ReviewForm";
import { analyzeQuote, analyzeQuoteFile, confirmQuote, listQuotes } from "./services/api";
import type { QuoteData, QuoteFormData, QuoteResponse } from "./types/quote";
import { toApiData, toFormData } from "./utils/quote";
import "./styles.css";

const SAMPLE_TEXT = `客户：广东天云工程有限公司
产品：市政护栏
规格：1800mm × 1200mm
材质：304 不锈钢
数量：20 套
单价：380 元/套
客户填写总金额：7600 元
交货要求：本月底完成
备注：表面喷涂黑色`;

export default function App() {
  const [rawText, setRawText] = useState(SAMPLE_TEXT);
  const [inputMode, setInputMode] = useState<InputMode>("text");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [fileAnalyzed, setFileAnalyzed] = useState(false);
  const [quote, setQuote] = useState<QuoteResponse | null>(null);
  const [form, setForm] = useState<QuoteFormData | null>(null);
  const [records, setRecords] = useState<QuoteResponse[]>([]);
  const [analyzing, setAnalyzing] = useState(false);
  const [saving, setSaving] = useState(false);
  const [recordsLoading, setRecordsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [recordsError, setRecordsError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const [reviewDirty, setReviewDirty] = useState(false);

  const loadRecords = useCallback(async () => {
    setRecordsLoading(true);
    setRecordsError(null);
    try {
      const response = await listQuotes();
      setRecords(response.items);
    } catch (requestError) {
      setRecordsError(requestError instanceof Error ? requestError.message : "审核记录加载失败");
    } finally {
      setRecordsLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadRecords();
  }, [loadRecords]);

  const visibleMissingFields = useMemo(() => {
    if (!quote || !form) return [];
    return quote.missing_fields.filter((field) => !form[field].trim());
  }, [quote, form]);

  async function handleAnalyze() {
    setAnalyzing(true);
    setError(null);
    setSuccess(null);
    try {
      const response = await analyzeQuote(rawText);
      setQuote(response);
      setForm(toFormData(response.ai_result));
      setReviewDirty(false);
      await loadRecords();
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "AI 分析失败，请稍后重试。");
    } finally {
      setAnalyzing(false);
    }
  }

  function handleFileSelect(file: File | null) {
    setError(null);
    setFileAnalyzed(false);
    if (!file) {
      setSelectedFile(null);
      return;
    }
    const extension = file.name.split(".").pop()?.toLowerCase();
    if (!extension || !["pdf", "docx", "txt"].includes(extension)) {
      setSelectedFile(null);
      setError("不支持的文件类型，仅支持 PDF、DOCX 和 TXT 文件。");
      return;
    }
    if (file.size > 10 * 1024 * 1024) {
      setSelectedFile(null);
      setError("文件大小不能超过 10MB。");
      return;
    }
    setSelectedFile(file);
  }

  async function handleFileAnalyze() {
    if (!selectedFile) return;
    setAnalyzing(true);
    setError(null);
    setSuccess(null);
    try {
      const response = await analyzeQuoteFile(selectedFile);
      setQuote(response);
      setForm(toFormData(response.ai_result));
      setFileAnalyzed(true);
      setReviewDirty(false);
      await loadRecords();
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "文件识别失败，请稍后重试。");
    } finally {
      setAnalyzing(false);
    }
  }

  function handleFieldChange(field: keyof QuoteData, value: string) {
    setForm((current) => current ? { ...current, [field]: value } : current);
    setReviewDirty(true);
    setSuccess(null);
  }

  async function handleConfirm() {
    if (!quote || !form) return;
    setSaving(true);
    setError(null);
    setSuccess(null);
    try {
      const response = await confirmQuote(quote.id, toApiData(form));
      setQuote(response);
      setForm(toFormData(response.confirmed_result ?? response.ai_result));
      setReviewDirty(false);
      setSuccess("审核已确认并保存");
      await loadRecords();
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "确认保存失败，请稍后重试。");
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand-mark">AI</div>
        <div><h1>企业 AI 智能报价审核系统</h1><p>报价提取 · 金额校验 · 人工复核</p></div>
        <span className="mode-badge">模拟 AI 演示模式</span>
      </header>

      <main>
        <div className="page-intro">
          <div><span className="eyebrow">报价审核工作台</span><h2>新建报价审核</h2><p>AI 只负责提取客户明确提供的信息，所有确定性金额均由后端程序计算。</p></div>
          <div className="workflow"><span className="active">1 输入</span><i /> <span className={quote ? "active" : ""}>2 复核</span><i /> <span className={quote?.status === "CONFIRMED" ? "active" : ""}>3 确认</span></div>
        </div>

        {error && <div className="global-message error-message" role="alert"><strong>操作失败</strong><span>{error}</span><button type="button" onClick={() => setError(null)} aria-label="关闭错误提示">×</button></div>}
        {success && <div className="global-message success-banner" role="status"><strong>✓ {success}</strong><span>记录状态已更新为已确认。</span></div>}

        <QuoteInput
          value={rawText}
          loading={analyzing}
          mode={inputMode}
          file={selectedFile}
          fileAnalyzed={fileAnalyzed}
          onChange={setRawText}
          onModeChange={(mode) => { setInputMode(mode); setError(null); }}
          onFileSelect={handleFileSelect}
          onAnalyze={() => void (inputMode === "text" ? handleAnalyze() : handleFileAnalyze())}
        />

        {quote && form && (
          <section className="panel review-panel" aria-labelledby="review-title">
            <div className="section-heading review-heading">
              <div><span className="eyebrow">步骤 2</span><h2 id="review-title">AI 识别结果与人工复核</h2><p>请核对并修正识别结果，空字段不会被系统自行补全。</p></div>
              <span className={`large-status ${quote.status === "CONFIRMED" ? "confirmed" : "pending"}`}>{quote.status === "CONFIRMED" ? "已确认" : "待审核"}</span>
            </div>

            <MissingFieldsAlert fields={visibleMissingFields} />
            <div className="review-layout">
              <ReviewForm form={form} initialMissingFields={quote.missing_fields} disabled={saving || quote.status === "CONFIRMED"} onChange={handleFieldChange} />
              <AmountAudit quote={quote} reviewDirty={reviewDirty} />
            </div>
            <div className="confirm-bar">
              <div><strong>人工确认</strong><span>确认后将保存复核结果，并由后端重新计算金额与异常。</span></div>
              <button className="button primary" type="button" onClick={() => void handleConfirm()} disabled={saving || quote.status === "CONFIRMED"}>
                {saving ? <><span className="spinner" aria-hidden="true" />正在保存…</> : quote.status === "CONFIRMED" ? "已确认保存" : "确认并保存"}
              </button>
            </div>
          </section>
        )}

        <RecentQuotes quotes={records} loading={recordsLoading} error={recordsError} />
      </main>
      <footer>企业 AI 智能报价审核系统 · 演示版</footer>
    </div>
  );
}
