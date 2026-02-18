"""Document Whisperer Agent."""

from pathlib import Path
import hashlib
import uuid

from agents.document_whisperer.schemas import ProcessedDocument, DocumentType, ExtractedEntity
from core.nlp import EntityExtractor, TextProcessor
from core.security import MetadataStripper


class DocumentWhispererAgent:
    """Document Whisperer - OCR and summarize documents with source protection."""
    
    def __init__(self):
        self.entity_extractor = EntityExtractor()
        self.text_processor = TextProcessor()
        self.metadata_stripper = MetadataStripper()
    
    def _detect_type(self, path: Path) -> DocumentType:
        suffix = path.suffix.lower()
        type_map = {".pdf": DocumentType.PDF, ".png": DocumentType.IMAGE,
                    ".jpg": DocumentType.IMAGE, ".docx": DocumentType.WORD,
                    ".txt": DocumentType.TEXT}
        return type_map.get(suffix, DocumentType.UNKNOWN)
    
    async def process_document(self, file_path: str | Path,
                              strip_metadata: bool = True) -> ProcessedDocument:
        path = Path(file_path)
        content = path.read_bytes()
        content_hash = hashlib.sha256(content).hexdigest()
        
        # Extract text (simplified - would use pytesseract for OCR)
        if path.suffix.lower() == ".txt":
            text = path.read_text()
        else:
            text = f"[OCR text from {path.name}]"  # Placeholder
        
        # Clean and process text
        cleaned = self.text_processor.clean(text)
        
        # Extract entities
        entity_result = self.entity_extractor.extract(cleaned)
        entities = [ExtractedEntity(e.text, e.entity_type.value, e.confidence)
                   for e in entity_result.entities]
        
        # Generate summary
        stats = self.text_processor.get_statistics(cleaned)
        summary = f"Document contains {stats.word_count} words across {stats.sentence_count} sentences."
        
        # Strip metadata if requested
        stripped = []
        if strip_metadata:
            result = self.metadata_stripper.strip_text(cleaned)
            cleaned, stripped = result
        
        return ProcessedDocument(
            doc_id=str(uuid.uuid4())[:8],
            original_filename=path.name,
            doc_type=self._detect_type(path),
            page_count=1,
            extracted_text=cleaned,
            summary=summary,
            entities=entities,
            metadata_stripped=strip_metadata,
            stripped_metadata=stripped,
            content_hash=content_hash,
        )
