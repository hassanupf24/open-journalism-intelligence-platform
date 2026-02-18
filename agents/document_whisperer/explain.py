"""Document Whisperer Explainability - Explanations for document analysis."""

from agents.document_whisperer.schemas import ProcessedDocument
from core.explainability import Explanation, ExplanationGenerator


class DocumentWhispererExplainer:
    """Generate explanations for Document Whisperer outputs."""

    def __init__(self):
        self.generator = ExplanationGenerator("document_whisperer")

    def explain_document(self, doc: ProcessedDocument) -> Explanation:
        """Generate explanation for a processed document."""
        steps = [
            f"Processed document: {doc.original_filename}",
            f"Document type: {doc.doc_type.value}",
            f"Extracted text from {doc.page_count} page(s)",
            f"Identified {len(doc.entities)} entities",
        ]

        entity_types = {}
        for e in doc.entities:
            entity_types[e.entity_type] = entity_types.get(e.entity_type, 0) + 1
        for etype, count in sorted(entity_types.items(), key=lambda x: -x[1]):
            steps.append(f"  - {etype}: {count} instances")

        if doc.metadata_stripped:
            steps.append(f"Stripped {len(doc.stripped_metadata)} metadata fields for source protection")

        anomaly_count = doc.provenance.get("anomalies", 0)
        if anomaly_count > 0:
            steps.append(f"⚠️ Detected {anomaly_count} anomalies requiring review")

        uncertainty = []
        if doc.doc_type.value != "text":
            uncertainty.append("OCR-based extraction may contain errors")
        if len(doc.entities) == 0:
            uncertainty.append("No entities found - text may be poorly formatted")

        return Explanation(
            title=f"Document Analysis: {doc.original_filename}",
            summary=doc.summary,
            reasoning_steps=steps,
            evidence_links=[],
            confidence=0.8 if doc.entities else 0.4,
            uncertainty_factors=uncertainty,
        )

    def explain_cross_references(self, refs: list, doc_count: int) -> Explanation:
        """Explain cross-document entity references."""
        steps = [
            f"Analyzed {doc_count} documents for cross-references",
            f"Found {len(refs)} entities appearing in multiple documents",
        ]

        for ref in refs[:10]:
            steps.append(
                f"  '{ref.entity}' appears in {len(ref.doc_ids)} documents "
                f"(significance: {ref.significance:.2f})"
            )

        return Explanation(
            title="Cross-Document Analysis",
            summary=f"Found {len(refs)} shared entities across {doc_count} documents",
            reasoning_steps=steps,
            evidence_links=[],
            confidence=0.7 if refs else 0.3,
            uncertainty_factors=["Entity matching is case-insensitive and may produce false positives"],
        )
