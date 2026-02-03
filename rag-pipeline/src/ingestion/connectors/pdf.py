from typing import Dict, List, Any
from docling.document_converter import DocumentConverter
from docling.dataclasses import Document as DoclingDocument
import logging

logger = logging.getLogger(__name__)


class PDFConnector:
    """PDF connector using Docling for advanced document processing with multi-column layout support."""
    
    def __init__(self, file_path: str):
        """
        Initialize PDF connector.
        
        Args:
            file_path: Path to the PDF file
        """
        self.file_path = file_path
        self.converter = DocumentConverter()

    def extract_with_docling(self) -> Dict[str, Any]:
        """
        Extract content from PDF using Docling with multi-column layout support.
        
        Returns:
            Dictionary containing extracted content and metadata
        """
        try:
            # Convert PDF using Docling
            result = self.converter.convert(self.file_path)
            doc = result.document
            
            # Extract structured content
            content = self._parse_document_structure(doc)
            
            metadata = {
                "source": self.file_path,
                "total_pages": len(doc.pages) if hasattr(doc, 'pages') else 0,
                "extraction_method": "docling",
                "multi_column_detected": self._detect_multi_column(doc)
            }
            
            return {
                "content": content,
                "metadata": metadata,
                "raw_document": doc
            }
        except Exception as e:
            logger.error(f"Error extracting PDF with Docling: {e}")
            raise

    def extract_text(self) -> str:
        """
        Extract plain text from PDF.
        
        Returns:
            Extracted text as string
        """
        result = self.extract_with_docling()
        return result["content"]

    def _parse_document_structure(self, doc: DoclingDocument) -> str:
        """
        Parse document structure respecting multi-column layouts.
        
        Args:
            doc: Docling Document object
            
        Returns:
            Structured text content
        """
        content_parts = []
        
        if hasattr(doc, 'pages'):
            for page_num, page in enumerate(doc.pages, 1):
                # Handle multi-column layouts by organizing blocks spatially
                content_parts.append(f"--- Page {page_num} ---")
                
                if hasattr(page, 'blocks'):
                    # Sort blocks by spatial position (top-left to bottom-right)
                    sorted_blocks = sorted(
                        page.blocks,
                        key=lambda b: (getattr(b, 'bbox', {}).y0, getattr(b, 'bbox', {}).x0)
                        if hasattr(b, 'bbox') else (0, 0)
                    )
                    
                    for block in sorted_blocks:
                        if hasattr(block, 'text'):
                            content_parts.append(block.text)
                        elif hasattr(block, 'content'):
                            content_parts.append(str(block.content))
        else:
            # Fallback to direct markdown export
            if hasattr(doc, 'export_to_markdown'):
                content_parts.append(doc.export_to_markdown())
            else:
                content_parts.append(str(doc))
        
        return "\n".join(content_parts)

    def _detect_multi_column(self, doc: DoclingDocument) -> bool:
        """
        Detect if document has multi-column layouts.
        
        Args:
            doc: Docling Document object
            
        Returns:
            True if multi-column layout detected
        """
        if not hasattr(doc, 'pages'):
            return False
        
        for page in doc.pages:
            if hasattr(page, 'blocks') and len(page.blocks) > 0:
                # Check if blocks are arranged in multiple columns
                x_positions = []
                for block in page.blocks:
                    if hasattr(block, 'bbox') and hasattr(block.bbox, 'x0'):
                        x_positions.append(block.bbox.x0)
                
                # If blocks have significantly different x positions, likely multi-column
                if len(set(x_positions)) > 2:
                    return True
        
        return False