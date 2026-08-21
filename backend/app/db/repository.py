from __future__ import annotations

import json
import sqlite3
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

from app.core.exceptions import DatabaseError, InvalidQuoteStatusError, QuoteNotFoundError
from app.db.models import CREATE_QUOTES_TABLE_SQL, CREATE_STATUS_INDEX_SQL
from app.schemas.quote import AmountAnomaly, QuoteData, QuoteResponse, QuoteStatus


def _json_default(value: object) -> str:
    if isinstance(value, Decimal):
        return str(value)
    raise TypeError(f"Object of type {type(value).__name__} is not JSON serializable")


class QuoteRepository:
    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path

    def initialize(self) -> None:
        try:
            self.database_path.parent.mkdir(parents=True, exist_ok=True)
            with self._connect() as connection:
                connection.execute(CREATE_QUOTES_TABLE_SQL)
                connection.execute(CREATE_STATUS_INDEX_SQL)
        except sqlite3.Error as exc:
            raise DatabaseError() from exc

    def create(
        self,
        raw_text: str,
        ai_result: QuoteData,
        calculated_total_price: Decimal | None,
        missing_fields: list[str],
        anomalies: list[AmountAnomaly],
    ) -> QuoteResponse:
        now = datetime.now(UTC).isoformat()
        try:
            with self._connect() as connection:
                cursor = connection.execute(
                    """
                    INSERT INTO quotes (
                        raw_text, ai_result, confirmed_result,
                        calculated_total_price, customer_total_price,
                        missing_fields, anomalies, status,
                        created_at, updated_at, confirmed_at
                    ) VALUES (?, ?, NULL, ?, ?, ?, ?, ?, ?, ?, NULL)
                    """,
                    (
                        raw_text,
                        self._dump(ai_result.model_dump()),
                        self._decimal_text(calculated_total_price),
                        self._decimal_text(ai_result.customer_total_price),
                        self._dump(missing_fields),
                        self._dump([item.model_dump() for item in anomalies]),
                        QuoteStatus.PENDING_REVIEW.value,
                        now,
                        now,
                    ),
                )
                quote_id = int(cursor.lastrowid)
        except sqlite3.Error as exc:
            raise DatabaseError() from exc
        return self.get(quote_id)

    def confirm(
        self,
        quote_id: int,
        confirmed_result: QuoteData,
        calculated_total_price: Decimal | None,
        missing_fields: list[str],
        anomalies: list[AmountAnomaly],
    ) -> QuoteResponse:
        now = datetime.now(UTC).isoformat()
        try:
            with self._connect() as connection:
                row = connection.execute(
                    "SELECT status FROM quotes WHERE id = ?", (quote_id,)
                ).fetchone()
                if row is None:
                    raise QuoteNotFoundError(quote_id)
                if row["status"] != QuoteStatus.PENDING_REVIEW.value:
                    raise InvalidQuoteStatusError()
                connection.execute(
                    """
                    UPDATE quotes
                    SET confirmed_result = ?, calculated_total_price = ?,
                        customer_total_price = ?, missing_fields = ?, anomalies = ?,
                        status = ?, updated_at = ?, confirmed_at = ?
                    WHERE id = ?
                    """,
                    (
                        self._dump(confirmed_result.model_dump()),
                        self._decimal_text(calculated_total_price),
                        self._decimal_text(confirmed_result.customer_total_price),
                        self._dump(missing_fields),
                        self._dump([item.model_dump() for item in anomalies]),
                        QuoteStatus.CONFIRMED.value,
                        now,
                        now,
                        quote_id,
                    ),
                )
        except (QuoteNotFoundError, InvalidQuoteStatusError):
            raise
        except sqlite3.Error as exc:
            raise DatabaseError() from exc
        return self.get(quote_id)

    def get(self, quote_id: int) -> QuoteResponse:
        try:
            with self._connect() as connection:
                row = connection.execute("SELECT * FROM quotes WHERE id = ?", (quote_id,)).fetchone()
        except sqlite3.Error as exc:
            raise DatabaseError() from exc
        if row is None:
            raise QuoteNotFoundError(quote_id)
        return self._to_response(row)

    def list(self, limit: int, offset: int, status: QuoteStatus | None) -> tuple[list[QuoteResponse], int]:
        where = " WHERE status = ?" if status else ""
        parameters: list[Any] = [status.value] if status else []
        try:
            with self._connect() as connection:
                total = connection.execute(
                    f"SELECT COUNT(*) FROM quotes{where}", parameters
                ).fetchone()[0]
                rows = connection.execute(
                    f"SELECT * FROM quotes{where} ORDER BY created_at DESC, id DESC LIMIT ? OFFSET ?",
                    [*parameters, limit, offset],
                ).fetchall()
        except sqlite3.Error as exc:
            raise DatabaseError() from exc
        return [self._to_response(row) for row in rows], int(total)

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path, timeout=5)
        connection.row_factory = sqlite3.Row
        return connection

    @staticmethod
    def _dump(value: object) -> str:
        return json.dumps(value, ensure_ascii=False, default=_json_default, separators=(",", ":"))

    @staticmethod
    def _decimal_text(value: Decimal | None) -> str | None:
        return str(value) if value is not None else None

    @staticmethod
    def _to_response(row: sqlite3.Row) -> QuoteResponse:
        return QuoteResponse(
            id=row["id"],
            raw_text=row["raw_text"],
            ai_result=QuoteData.model_validate(json.loads(row["ai_result"])),
            confirmed_result=(
                QuoteData.model_validate(json.loads(row["confirmed_result"]))
                if row["confirmed_result"] is not None
                else None
            ),
            calculated_total_price=row["calculated_total_price"],
            customer_total_price=row["customer_total_price"],
            missing_fields=json.loads(row["missing_fields"]),
            anomalies=[AmountAnomaly.model_validate(item) for item in json.loads(row["anomalies"])],
            status=row["status"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
            confirmed_at=row["confirmed_at"],
        )
