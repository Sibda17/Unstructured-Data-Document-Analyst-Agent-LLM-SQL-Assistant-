import sqlite3
import pandas as pd
from typing import List, Dict, Any

class DatabaseManager:
    def __init__(self, db_path: str = "data/processed_database.db"):
        self.db_path = db_path
        self.init_db()

    def get_connection(self):
        return sqlite3.connect(self.db_path)

    def init_db(self):
        """Creates the support_tickets table schema if it does not exist."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS support_tickets (
                    doc_id TEXT PRIMARY KEY,
                    category TEXT NOT NULL,
                    issue_severity TEXT NOT NULL,
                    sentiment_score REAL NOT NULL,
                    price_mentioned REAL DEFAULT 0.0,
                    summary TEXT NOT NULL,
                    timestamp TEXT NOT NULL
                )
            """)
            conn.commit()

    def insert_records(self, records: List[Dict[str, Any]]):
        """Bulk inserts or replaces extracted JSON metadata into SQLite."""
        if not records:
            return
            
        df = pd.DataFrame(records)
        with self.get_connection() as conn:
            df.to_sql("support_tickets", conn, if_exists="replace", index=False)
            print(f"[DatabaseManager] Successfully ingested {len(df)} records into 'support_tickets'.")

    def execute_query(self, sql_query: str) -> pd.DataFrame:
        """Executes a SQL query and returns results as a Pandas Dataframe."""
        with self.get_connection() as conn:
            try:
                df = pd.read_sql_query(sql_query, conn)
                return df
            except Exception as e:
                print(f"[DB Execution Error] {e}")
                return pd.DataFrame()
