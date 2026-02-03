import json
import hashlib
from datetime import datetime, timezone
from typing import Dict, Any

# from .schema import StandardDocument
from ingestion.schema import StandardDocument
from ingestion.connectors.api import APIConnector


class RAGProcessor:
    @staticmethod
    def normalize_response(raw_data: Dict[str, Any], url: str) -> StandardDocument:
        """
        Extract content from common fields ("body", "text", "content") or fallback
        to JSON dump. Enrich metadata with fetch timestamp and source URL.
        """
        content = None
        for key in ("body", "text", "content"):
            if key in raw_data and raw_data[key]:
                content = raw_data[key]
                break

        if content is None:
            content = json.dumps(raw_data, ensure_ascii=False)

        metadata = dict(raw_data.get("metadata") or {})
        fetched_at = datetime.now(timezone.utc).isoformat()
        metadata.update({"fetched_at": fetched_at, "source_url": url})

        doc = StandardDocument(
            content=content,
            source_url=url,
            metadata=metadata,
            timestamp=datetime.now(timezone.utc),
        )
        doc.generate_id()
        return doc

    @staticmethod
    def generate_embeddings(doc: StandardDocument) -> StandardDocument:
        """
        Placeholder embedding: use SHA-256 digest bytes converted to floats in [0,1].
        Replace with sentence-transformers or other model later.
        """
        digest = hashlib.sha256(doc.content.encode("utf-8")).digest()
        doc.embedding = [b / 255.0 for b in digest]  # 32-dim float vector
        return doc

    @classmethod
    def process_raw(cls, raw_data: Dict[str, Any], url: str) -> StandardDocument:
        doc = cls.normalize_response(raw_data, url)
        doc = cls.generate_embeddings(doc)
        return doc


def main():
    connector = APIConnector(base_url="https://example.com")
    try:
        raw = connector.fetch_data("dummy-endpoint")
    except Exception:
        raw = {"text": "This is a dummy document fetched from a dummy endpoint."}

    processor = RAGProcessor()
    doc = processor.process_raw(raw, url="https://example.com/dummy-endpoint")
    # Print JSON representation of StandardDocument (Pydantic v2 compatible)
    print(json.dumps(doc.model_dump(), indent=2, default=str, ensure_ascii=False))


if __name__ == "__main__":
    main()
