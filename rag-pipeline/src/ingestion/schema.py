from pydantic import BaseModel, Field
from typing import Any, Dict, Optional, List
from datetime import datetime, timezone
import hashlib

class StandardDocument(BaseModel):
    id: Optional[str] = None
    content: str
    source_url: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    embedding: Optional[List[float]] = None

    def generate_id(self) -> str:
        """
        Generate a SHA-256 hash of the content and set it as the document id.
        """
        if not self.content:
            raise ValueError("Cannot generate id for empty content")
        h = hashlib.sha256(self.content.encode("utf-8")).hexdigest()
        self.id = h
        return h