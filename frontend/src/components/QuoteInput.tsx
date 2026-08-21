import { useRef, useState } from "react";
import type { DragEvent } from "react";

export type InputMode = "text" | "file";

interface QuoteInputProps {
  value: string;
  loading: boolean;
  mode: InputMode;
  file: File | null;
  fileAnalyzed: boolean;
  onChange: (value: string) => void;
  onModeChange: (mode: InputMode) => void;
  onFileSelect: (file: File | null) => void;
  onAnalyze: () => void;
}

function formatFileSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`;
}

export function QuoteInput({
  value,
  loading,
  mode,
  file,
  fileAnalyzed,
  onChange,
  onModeChange,
  onFileSelect,
  onAnalyze,
}: QuoteInputProps) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [dragging, setDragging] = useState(false);

  function handleDrop(event: DragEvent<HTMLDivElement>) {
    event.preventDefault();
    setDragging(false);
    onFileSelect(event.dataTransfer.files[0] ?? null);
  }

  return (
    <section className="panel input-panel" aria-labelledby="quote-input-title">
      <div className="section-heading">
        <div>
          <span className="eyebrow">步骤 1</span>
          <h2 id="quote-input-title">客户原始报价输入</h2>
          <p>粘贴客户原文，系统只提取明确提供的信息，不进行猜测。</p>
        </div>
      </div>

      <div className="input-tabs" role="tablist" aria-label="报价录入方式">
        <button type="button" role="tab" aria-selected={mode === "text"} className={mode === "text" ? "active" : ""} onClick={() => onModeChange("text")}>文本识别</button>
        <button type="button" role="tab" aria-selected={mode === "file"} className={mode === "file" ? "active" : ""} onClick={() => onModeChange("file")}>文件识别</button>
      </div>

      {mode === "text" ? (
        <>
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
        </>
      ) : (
        <>
          <div
            className={`upload-zone ${dragging ? "dragging" : ""}`}
            onDragEnter={(event) => { event.preventDefault(); setDragging(true); }}
            onDragOver={(event) => event.preventDefault()}
            onDragLeave={() => setDragging(false)}
            onDrop={handleDrop}
          >
            <input
              ref={inputRef}
              className="sr-only"
              type="file"
              accept=".pdf,.docx,.txt"
              onChange={(event) => onFileSelect(event.target.files?.[0] ?? null)}
            />
            <button type="button" className="upload-picker" onClick={() => inputRef.current?.click()} disabled={loading}>
              <span className="file-icon" aria-hidden="true">↑</span>
              <strong>拖拽文件到此处，或点击选择文件</strong>
              <span>支持 PDF、Word（DOCX）和 TXT，最大 10MB</span>
            </button>
          </div>

          {file && (
            <div className="selected-file" role="status">
              <span className="selected-file-icon" aria-hidden="true">DOC</span>
              <div><strong>{file.name}</strong><span>{formatFileSize(file.size)}</span></div>
              <span className={`file-state ${fileAnalyzed ? "done" : ""}`}>{fileAnalyzed ? "识别完成" : "文件已选择"}</span>
              <button type="button" onClick={() => onFileSelect(null)} disabled={loading} aria-label="移除已选文件">×</button>
            </div>
          )}

          <div className="input-actions file-actions">
            <span>{file ? "文件将在内存中解析，不会永久保存" : "请选择一个支持的文件"}</span>
            <button className="button primary" type="button" onClick={onAnalyze} disabled={loading || !file}>
              {loading ? <><span className="spinner" aria-hidden="true" />正在分析…</> : "AI 智能识别"}
            </button>
          </div>
        </>
      )}
    </section>
  );
}
