import os
import re
from typing import Optional
from google import genai

SCHEMA_CONTEXT = """
Database Schema for table `support_tickets`:
- doc_id (TEXT PRIMARY KEY): Unique ticket/document identifier
- category (TEXT): Issue category ('Billing', 'Technical Support', 'Outage', 'Product Feedback', 'General')
- issue_severity (TEXT): Classification ('Low', 'Medium', 'High', 'Critical')
- sentiment_score (REAL): Sentiment value between -1.0 (negative) and +1.0 (positive)
- price_mentioned (REAL): Financial value mentioned in ticket (0.0 if none)
- summary (TEXT): Brief summary of issue
- timestamp (TEXT): Date in YYYY-MM-DD format
"""

class TextToSQLEngine:
    def __init__(self, api_key: Optional[str] = None):
        key = api_key or os.environ.get("GEMINI_API_KEY")
        if not key:
            raise ValueError("GEMINI_API_KEY must be provided or set as an environment variable.")
        self.client = genai.Client(api_key=key)

    def generate_sql(self, natural_language_query: str) -> str:
        """Converts user query into valid SQLite query using Gemini."""
        prompt = f"""
        You are an expert SQL Data Analyst.
        Given the following database schema:
        {SCHEMA_CONTEXT}

        Convert the user's natural language query into a valid, standard SQLite query.
        
        Strict Rules:
        1. Return ONLY the executable SQL query string.
        2. Do NOT wrap query in markdown formatting like ```sql ... ``` or backticks.
        3. Do NOT include commentary or explanations.
        4. Case-insensitive string matches should use UPPER() or LIKE.

        User Prompt: {natural_language_query}
        SQL Query:
        """
        
        response = self.client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt
        )
        
        # Clean potential markdown output
        sql_query = response.text.strip()
        sql_query = re.sub(r"^```sql\s*", "", sql_query, flags=re.IGNORECASE)
        sql_query = re.sub(r"^```\s*", "", sql_query, flags=re.IGNORECASE)
        sql_query = re.sub(r"\s*```$", "", sql_query, flags=re.IGNORECASE)
        return sql_query.strip()
