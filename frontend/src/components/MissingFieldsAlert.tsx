import type { QuoteData } from "../types/quote";
import { fieldLabels } from "../utils/quote";

interface MissingFieldsAlertProps {
  fields: Array<keyof QuoteData>;
}

export function MissingFieldsAlert({ fields }: MissingFieldsAlertProps) {
  if (fields.length === 0) return null;
  return (
    <div className="alert warning" role="status">
      <div className="alert-icon" aria-hidden="true">!</div>
      <div>
        <strong>以下信息缺失，需要人工确认</strong>
        <div className="missing-tags">
          {fields.map((field) => <span key={field}>{fieldLabels[field]}</span>)}
        </div>
      </div>
    </div>
  );
}
