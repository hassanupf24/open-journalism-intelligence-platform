"""Tests for Document Whisperer Agent."""

import pytest
from datetime import datetime
from agents.document_whisperer.schemas import ProcessedDocument, DocumentType, ExtractedEntity
from agents.document_whisperer.pipeline import (
    AnomalyDetector, DocumentAnomaly, TextExtractor,
)


class TestDocumentWhispererSchemas:
    def test_document_type_enum(self):
        assert DocumentType.PDF.value == "pdf"
        assert DocumentType.IMAGE.value == "image"
        assert DocumentType.TEXT.value == "text"

    def test_extracted_entity(self):
        entity = ExtractedEntity("Acme Corp", "ORG", 0.95)
        assert entity.text == "Acme Corp"
        assert entity.entity_type == "ORG"
        assert entity.confidence == 0.95

    def test_processed_document(self):
        doc = ProcessedDocument(
            doc_id="test1",
            original_filename="test.pdf",
            doc_type=DocumentType.PDF,
            page_count=5,
            extracted_text="Sample text content",
            summary="Test summary",
            entities=[ExtractedEntity("Alice", "PERSON", 0.9)],
            metadata_stripped=True,
            stripped_metadata=["email", "phone"],
            content_hash="abc123",
        )
        assert doc.doc_id == "test1"
        assert len(doc.entities) == 1
        assert doc.metadata_stripped is True


class TestAnomalyDetector:
    def test_detect_redactions(self):
        detector = AnomalyDetector()
        text = "This document has [REDACTED] sections and ████████ areas."
        anomalies = detector.detect(text, DocumentType.TEXT)
        redaction_types = [a.anomaly_type for a in anomalies]
        assert "redaction_detected" in redaction_types

    def test_detect_formatting_gaps(self):
        detector = AnomalyDetector()
        text = "Before gap.\n\n\n\n\n\n\n\nAfter gap."
        anomalies = detector.detect(text, DocumentType.TEXT)
        gap_types = [a.anomaly_type for a in anomalies]
        assert "formatting_gap" in gap_types

    def test_no_anomalies_in_clean_text(self):
        detector = AnomalyDetector()
        text = "This is a clean document with no issues."
        anomalies = detector.detect(text, DocumentType.TEXT)
        assert len(anomalies) == 0
