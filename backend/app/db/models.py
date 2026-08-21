CREATE_QUOTES_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS quotes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    raw_text TEXT NOT NULL,
    ai_result TEXT NOT NULL,
    confirmed_result TEXT,
    calculated_total_price TEXT,
    customer_total_price TEXT,
    missing_fields TEXT NOT NULL,
    anomalies TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('PENDING_REVIEW', 'CONFIRMED')),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    confirmed_at TEXT
)
"""

CREATE_STATUS_INDEX_SQL = """
CREATE INDEX IF NOT EXISTS idx_quotes_status_created_at
ON quotes(status, created_at DESC)
"""
