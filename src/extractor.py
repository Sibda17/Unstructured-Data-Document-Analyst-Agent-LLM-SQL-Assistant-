import os
import json
from typing import List, Optional
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

# Define Pydantic Schema for structured extraction
class TicketMetadata(BaseModel):
    doc_id: str = Field(description="Unique identifier for the document")
    category: str = Field(description="Issue category: Billing, Technical Support, Outage, Product Feedback, or General")
    issue_severity: str = Field(description="Severity classification: Low, Medium, High, or Critical")
    sentiment_score: float = Field(description="Calculated sentiment score ranging strictly from -1.0 (very negative) to +1.0 (very positive)")
    price_mentioned: Optional[float] = Field(default=0.0, description="Any financial or dollar amount explicitly referenced in text")
    summary: str = Field(description="A concise 1-sentence summary of the main user request or issue")

class ExtractorPipeline:
    def __init__(self, api_key: Optional[str] = None):
        key = api_key or os.environ.get("GEMINI_API_KEY")
        if not key:
            raise ValueError("GEMINI_API_KEY must be provided or set as an environment variable.")
        self.client = genai.Client(api_key=key)

    def extract_document(self, raw_doc: dict) -> dict:
        """Extracts structured metadata from a single unstructured document string."""
        prompt = f"""
        Extract structured metadata from the following document payload:
        Document ID: {raw_doc.get('doc_id')}
        Text: {raw_doc.get('text')}
        Timestamp: {raw_doc.get('timestamp')}
        """
        
        response = self.client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=TicketMetadata,
                temperature=0.1
            )
        )
        
        parsed_data = json.loads(response.text)
        parsed_data['timestamp'] = raw_doc.get('timestamp', '')
        return parsed_data

    def batch_extract(self, documents: List[dict]) -> List[dict]:
        """Runs metadata extraction across a list of raw documents."""
        results = []
        for doc in documents:
            try:
                extracted = self.extract_document(doc)
                results.append(extracted)
            except Exception as e:
                print(f"[Extractor Error] Failed processing document {doc.get('doc_id')}: {e}")
        return results
