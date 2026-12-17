"""Safe SQLite persistence and read-only query execution."""
from pathlib import Path
from typing import Any, Dict, List
from urllib.parse import quote
import re
import sqlite3
import pandas as pd


class DatabaseManager:
    REQUIRED = ("doc_id", "category", "issue_severity", "sentiment_score", "summary", "timestamp")
    COLUMNS = ("doc_id", "category", "issue_severity", "sentiment_score", "price_mentioned", "summary", "timestamp")

    def __init__(self, db_path: str = "data/processed_database.db") -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.init_db()

    def get_connection(self):
        return sqlite3.connect(str(self.db_path), timeout=30)

    def init_db(self) -> None:
        with self.get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS support_tickets (
                    doc_id TEXT PRIMARY KEY,
                    category TEXT NOT NULL,
                    issue_severity TEXT NOT NULL,
                    sentiment_score REAL NOT NULL CHECK(sentiment_score BETWEEN -1 AND 1),
                    price_mentioned REAL NOT NULL DEFAULT 0.0,
                    summary TEXT NOT NULL,
                    timestamp TEXT NOT NULL
                )
            """)

    def insert_records(self, records: List[Dict[str, Any]]) -> int:
        if not records:
            return 0
        rows = []
        for index, item in enumerate(records):
            missing = [key for key in self.REQUIRED if key not in item]
            if missing:
                raise ValueError(f"Record {index} missing fields: {', '.join(missing)}")
            score = float(item["sentiment_score"])
            if not -1 <= score <= 1:
                raise ValueError(f"Record {index} sentiment_score must be between -1 and 1.")
            rows.append((str(item["doc_id"]), str(item["category"]), str(item["issue_severity"]),
                         score, float(item.get("price_mentioned") or 0.0),
                         str(item["summary"]), str(item["timestamp"])))
        placeholders = ", ".join("?" for _ in self.COLUMNS)
        updates = ", ".join(f"{col}=excluded.{col}" for col in self.COLUMNS if col != "doc_id")
        sql = (f"INSERT INTO support_tickets ({', '.join(self.COLUMNS)}) VALUES ({placeholders}) "
               f"ON CONFLICT(doc_id) DO UPDATE SET {updates}")
        with self.get_connection() as conn:
            conn.executemany(sql, rows)
        return len(rows)

    @staticmethod
    def _read_only_authorizer(action, arg1, arg2, database, trigger):
        names = ("SQLITE_INSERT SQLITE_UPDATE SQLITE_DELETE SQLITE_CREATE_INDEX SQLITE_CREATE_TABLE "
                 "SQLITE_CREATE_TEMP_INDEX SQLITE_CREATE_TEMP_TABLE SQLITE_CREATE_TEMP_TRIGGER "
                 "SQLITE_CREATE_TEMP_VIEW SQLITE_CREATE_TRIGGER SQLITE_CREATE_VIEW SQLITE_DROP_INDEX "
                 "SQLITE_DROP_TABLE SQLITE_DROP_TEMP_INDEX SQLITE_DROP_TEMP_TABLE SQLITE_DROP_TEMP_TRIGGER "
                 "SQLITE_DROP_TEMP_VIEW SQLITE_DROP_TRIGGER SQLITE_DROP_VIEW SQLITE_ALTER_TABLE "
                 "SQLITE_ATTACH SQLITE_DETACH SQLITE_PRAGMA SQLITE_TRANSACTION SQLITE_SAVEPOINT "
                 "SQLITE_REINDEX SQLITE_ANALYZE").split()
        denied = {getattr(sqlite3, name) for name in names if hasattr(sqlite3, name)}
        return sqlite3.SQLITE_DENY if action in denied else sqlite3.SQLITE_OK

    def execute_query(self, sql_query: str) -> pd.DataFrame:
        if not isinstance(sql_query, str) or not sql_query.strip():
            raise ValueError("SQL query cannot be empty.")
        query = sql_query.strip()
        if not re.match(r"^(SELECT|WITH)\b", query, flags=re.IGNORECASE):
            raise ValueError("Only SELECT queries (including WITH queries) are allowed.")
        uri = f"file:{quote(str(self.db_path.resolve()))}?mode=ro"
        conn = sqlite3.connect(uri, uri=True, timeout=30)
        try:
            conn.set_authorizer(self._read_only_authorizer)
            return pd.read_sql_query(query, conn)
        except (sqlite3.Error, pd.errors.DatabaseError) as exc:
            raise ValueError(f"Query rejected or failed: {exc}") from exc
        finally:
            conn.close()
