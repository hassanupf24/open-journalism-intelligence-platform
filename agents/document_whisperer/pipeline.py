"""Document Whisperer Pipeline - Document processing and analysis."""

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any
import hashlib
import re
import uuid

from loguru import logger

from core.nlp import EntityExtractor, TextProcessor, ClaimExtractor
from core.security import MetadataStripper
from core.explainability import AuditTrail, AuditCategory
from agents.document_whisperer.schemas import (
    ProcessedDocument, DocumentType, ExtractedEntity,
)


@dataclass
class DocumentAnomaly:
    """An anomaly detected in document analysis."""
    anomaly_type: str
    severity: float
    description: str
    location: str
    evidence: str


@dataclass
class CrossReference:
    """Cross-reference between entities across documents."""
    entity: str
    doc_ids: list[str]
    contexts: list[str]
    significance: float


class TextExtractor:
    """Extract text from various document formats."""

    def extract(self, file_path: Path) -> tuple[str, int]:
        """Extract text and page count from a document."""
        suffix = file_path.suffix.lower()

        if suffix == ".txt":
            text = file_path.read_text(encoding="utf-8", errors="ignore")
            return text, 1
        elif suffix == ".pdf":
            return self._extract_pdf(file_path)
        elif suffix == ".docx":
            return self._extract_docx(file_path)
        else:
            return f"[Unsupported format: {suffix}]", 1

    def _extract_pdf(self, path: Path) -> tuple[str, int]:
        """Extract text from PDF using pypdf."""
        try:
            from pypdf import PdfReader
            reader = PdfReader(str(path))
            pages = []
            for page in reader.pages:
                pages.append(page.extract_text() or "")
            return "\n\n".join(pages), len(reader.pages)
        except ImportError:
            logger.warning("pypdf not installed, using placeholder")
            return f"[PDF text from {path.name}]", 1
        except Exception as e:
            logger.error(f"PDF extraction failed: {e}")
            return f"[Error extracting {path.name}]", 1

    def _extract_docx(self, path: Path) -> tuple[str, int]:
        """Extract text from Word documents."""
        try:
            from docx import Document
            doc = Document(str(path))
            paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
            return "\n\n".join(paragraphs), max(1, len(paragraphs) // 30)
        except ImportError:
            logger.warning("python-docx not installed, using placeholder")
            return f"[DOCX text from {path.name}]", 1
        except Exception as e:
            logger.error(f"DOCX extraction failed: {e}")
            return f"[Error extracting {path.name}]", 1


class AnomalyDetector:
    """Detect anomalies in documents."""

    DATE_PATTERN = re.compile(
        r'\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\w+ \d{1,2},? \d{4})\b'
    )
    REDACTION_PATTERNS = [
        re.compile(r'\[REDACTED\]', re.IGNORECASE),
        re.compile(r'█+'),
        re.compile(r'X{3,}'),
        re.compile(r'\*{3,}'),
    ]

    def detect(self, text: str, doc_type: DocumentType) -> list[DocumentAnomaly]:
        anomalies = []
        anomalies.extend(self._check_date_inconsistencies(text))
        anomalies.extend(self._check_redactions(text))
        anomalies.extend(self._check_formatting_anomalies(text))
        anomalies.extend(self._check_numerical_anomalies(text))
        return anomalies

    def _check_date_inconsistencies(self, text: str) -> list[DocumentAnomaly]:
        dates = self.DATE_PATTERN.findall(text)
        anomalies = []
        if len(set(dates)) > 5:
            anomalies.append(DocumentAnomaly(
                anomaly_type="date_proliferation",
                severity=0.4,
                description=f"Document contains {len(set(dates))} distinct dates",
                location="Throughout document",
                evidence=f"Dates found: {', '.join(list(set(dates))[:5])}...",
            ))
        return anomalies

    def _check_redactions(self, text: str) -> list[DocumentAnomaly]:
        anomalies = []
        for pattern in self.REDACTION_PATTERNS:
            matches = pattern.findall(text)
            if matches:
                anomalies.append(DocumentAnomaly(
                    anomaly_type="redaction_detected",
                    severity=0.8,
                    description=f"Found {len(matches)} potential redactions",
                    location="Various locations",
                    evidence=f"Pattern: {matches[0][:50]}",
                ))
        return anomalies

    def _check_formatting_anomalies(self, text: str) -> list[DocumentAnomaly]:
        anomalies = []
        lines = text.split("\n")
        empty_runs = 0
        max_empty_run = 0
        for line in lines:
            if not line.strip():
                empty_runs += 1
                max_empty_run = max(max_empty_run, empty_runs)
            else:
                empty_runs = 0
        if max_empty_run > 5:
            anomalies.append(DocumentAnomaly(
                anomaly_type="formatting_gap",
                severity=0.5,
                description=f"Large empty gap ({max_empty_run} blank lines) - possible removed content",
                location="Document body",
                evidence=f"Maximum consecutive blank lines: {max_empty_run}",
            ))
        return anomalies

    def _check_numerical_anomalies(self, text: str) -> list[DocumentAnomaly]:
        anomalies = []
        numbers = re.findall(r'\$[\d,]+\.?\d*', text)
        if numbers:
            values = []
            for n in numbers:
                try:
                    values.append(float(n.replace('$', '').replace(',', '')))
                except ValueError:
                    pass
            if values and max(values) > min(values) * 1000:
                anomalies.append(DocumentAnomaly(
                    anomaly_type="numerical_disparity",
                    severity=0.6,
                    description="Large disparity in monetary values detected",
                    location="Financial figures",
                    evidence=f"Range: ${min(values):,.2f} to ${max(values):,.2f}",
                ))
        return anomalies


class DocumentWhispererPipeline:
    """Full document processing pipeline."""

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.text_extractor = TextExtractor()
        self.entity_extractor = EntityExtractor()
        self.text_processor = TextProcessor()
        self.metadata_stripper = MetadataStripper()
        self.anomaly_detector = AnomalyDetector()
        self.claim_extractor = ClaimExtractor()
        self.audit = AuditTrail("document_whisperer")
        self._processed_docs: dict[str, ProcessedDocument] = {}

    async def process(self, file_path: str | Path,
                      strip_metadata: bool = True) -> ProcessedDocument:
        """Process a single document through the full pipeline."""
        start_time = datetime.utcnow()
        path = Path(file_path)

        # Step 1: Compute content hash
        content = path.read_bytes()
        content_hash = hashlib.sha256(content).hexdigest()

        # Step 2: Extract text
        text, page_count = self.text_extractor.extract(path)

        # Step 3: Clean text
        cleaned = self.text_processor.clean(text)

        # Step 4: Extract entities
        entity_result = self.entity_extractor.extract(cleaned)
        entities = [
            ExtractedEntity(e.text, e.entity_type.value, e.confidence)
            for e in entity_result.entities
        ]

        # Step 5: Detect anomalies
        doc_type = self._detect_type(path)
        anomalies = self.anomaly_detector.detect(cleaned, doc_type)

        # Step 6: Generate summary
        stats = self.text_processor.get_statistics(cleaned)
        claims = self.claim_extractor.extract_claims(cleaned)
        summary = self._generate_summary(stats, entities, anomalies, claims)

        # Step 7: Strip metadata if requested
        stripped = []
        if strip_metadata:
            cleaned, stripped = self.metadata_stripper.strip_text(cleaned)

        duration = (datetime.utcnow() - start_time).total_seconds() * 1000

        self.audit.log(
            operation="process_document",
            category=AuditCategory.PROCESSING,
            input_summary=f"File: {path.name} ({len(content)} bytes)",
            output_summary=f"Extracted {len(entities)} entities, {len(anomalies)} anomalies",
            duration_ms=duration,
        )

        doc = ProcessedDocument(
            doc_id=str(uuid.uuid4())[:8],
            original_filename=path.name,
            doc_type=doc_type,
            page_count=page_count,
            extracted_text=cleaned,
            summary=summary,
            entities=entities,
            metadata_stripped=strip_metadata,
            stripped_metadata=stripped,
            content_hash=content_hash,
            provenance={"anomalies": len(anomalies), "claims": len(claims)},
        )

        self._processed_docs[doc.doc_id] = doc
        return doc

    def _detect_type(self, path: Path) -> DocumentType:
        suffix = path.suffix.lower()
        type_map = {
            ".pdf": DocumentType.PDF, ".png": DocumentType.IMAGE,
            ".jpg": DocumentType.IMAGE, ".jpeg": DocumentType.IMAGE,
            ".docx": DocumentType.WORD, ".txt": DocumentType.TEXT,
        }
        return type_map.get(suffix, DocumentType.UNKNOWN)

    def _generate_summary(self, stats, entities, anomalies, claims) -> str:
        lines = [
            f"Document contains {stats.word_count} words across {stats.sentence_count} sentences.",
            f"Extracted {len(entities)} entities.",
        ]
        if anomalies:
            lines.append(f"⚠️ {len(anomalies)} anomalies detected.")
        if claims:
            lines.append(f"Found {len(claims)} verifiable claims.")
        return " ".join(lines)

    async def cross_reference(self, doc_ids: list[str]) -> list[CrossReference]:
        """Find entities that appear across multiple documents."""
        entity_docs: dict[str, list[tuple[str, str]]] = {}

        for doc_id in doc_ids:
            doc = self._processed_docs.get(doc_id)
            if not doc:
                continue
            for entity in doc.entities:
                key = entity.text.lower()
                entity_docs.setdefault(key, []).append((doc_id, entity.text))

        refs = []
        for key, appearances in entity_docs.items():
            if len(set(d for d, _ in appearances)) > 1:
                refs.append(CrossReference(
                    entity=appearances[0][1],
                    doc_ids=list(set(d for d, _ in appearances)),
                    contexts=[],
                    significance=min(1.0, len(appearances) / 5),
                ))

        refs.sort(key=lambda r: r.significance, reverse=True)
        return refs
