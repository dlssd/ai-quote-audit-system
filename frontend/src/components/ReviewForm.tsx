import type { QuoteData, QuoteFormData } from "../types/quote";
import { fieldLabels, numericFields, quoteFields } from "../utils/quote";

interface ReviewFormProps {
  form: QuoteFormData;
  initialMissingFields: Array<keyof QuoteData>;
  disabled: boolean;
  onChange: (field: keyof QuoteData, value: string) => void;
}

const units: Partial<Record<keyof QuoteData, string>> = {
  length: "mm",
  height: "mm",
  unit_price: "元",
  customer_total_price: "元",
};

export function ReviewForm({ form, initialMissingFields, disabled, onChange }: ReviewFormProps) {
  return (
    <div className="form-grid">
      {quoteFields.map((field) => {
        const isMissing = initialMissingFields.includes(field) && !form[field].trim();
        const unit = units[field];
        return (
          <label className={`field ${field === "specification" || field === "delivery_requirement" ? "wide" : ""}`} key={field}>
            <span className="field-label">
              {fieldLabels[field]}
              {isMissing && <span className="missing-badge">缺失</span>}
            </span>
            <span className="input-with-unit">
              <input
                aria-label={fieldLabels[field]}
                type={numericFields.has(field) ? "number" : "text"}
                min={numericFields.has(field) ? "0" : undefined}
                step={numericFields.has(field) ? "any" : undefined}
                value={form[field]}
                onChange={(event) => onChange(field, event.target.value)}
                disabled={disabled}
                placeholder={isMissing ? "请人工补充" : "—"}
                className={isMissing ? "is-missing" : ""}
              />
              {unit && <span className="unit">{unit}</span>}
            </span>
          </label>
        );
      })}
    </div>
  );
}
