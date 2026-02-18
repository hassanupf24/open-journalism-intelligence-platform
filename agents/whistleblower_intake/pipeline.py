"""Whistleblower Intake Pipeline - Secure processing pipeline."""

from datetime import datetime
from pathlib import Path
import hashlib
import uuid

from loguru import logger

from core.security import encrypt_data, decrypt_data, hash_data, MetadataStripper
from core.explainability import AuditTrail, AuditCategory
from agents.whistleblower_intake.schemas import (
    SecureSubmission, SubmissionAcknowledgment, IntakeReport,
    SubmissionStatus, TipPriority, TipCategory,
)


class ContentSanitizer:
    """Sanitize content to protect source identity."""

    def __init__(self):
        self.stripper = MetadataStripper()

    def sanitize(self, content: str) -> tuple[str, list[str]]:
        """Remove identifying metadata and return sanitized content."""
        sanitized, stripped = self.stripper.strip_text(content)
        return sanitized, stripped

    def sanitize_bytes(self, content: bytes) -> tuple[bytes, list[str]]:
        """Sanitize binary content."""
        try:
            text = content.decode("utf-8", errors="ignore")
            sanitized, stripped = self.sanitize(text)
            return sanitized.encode("utf-8"), stripped
        except Exception:
            return content, []


class PriorityClassifier:
    """Classify submission priority based on content."""

    PRIORITY_KEYWORDS = {
        TipPriority.CRITICAL: [
            "imminent", "danger", "life-threatening", "ongoing fraud",
            "immediate risk", "emergency",
        ],
        TipPriority.HIGH: [
            "corruption", "cover-up", "systematic", "evidence",
            "documents", "proof", "embezzlement",
        ],
        TipPriority.MEDIUM: [
            "concern", "irregularity", "questionable", "suspicious",
            "violation", "misconduct",
        ],
    }

    CATEGORY_KEYWORDS = {
        TipCategory.FRAUD: ["fraud", "embezzlement", "theft", "financial", "money"],
        TipCategory.CORRUPTION: ["corruption", "bribery", "kickback", "influence"],
        TipCategory.SAFETY: ["safety", "hazard", "danger", "risk", "health"],
        TipCategory.ENVIRONMENTAL: ["pollution", "contamination", "environmental", "toxic"],
        TipCategory.DISCRIMINATION: ["discrimination", "harassment", "bias", "retaliation"],
    }

    def classify_priority(self, content: str) -> TipPriority:
        content_lower = content.lower()
        for priority, keywords in self.PRIORITY_KEYWORDS.items():
            if any(kw in content_lower for kw in keywords):
                return priority
        return TipPriority.LOW

    def classify_category(self, content: str) -> TipCategory:
        content_lower = content.lower()
        best_category = TipCategory.OTHER
        best_count = 0
        for category, keywords in self.CATEGORY_KEYWORDS.items():
            count = sum(1 for kw in keywords if kw in content_lower)
            if count > best_count:
                best_count = count
                best_category = category
        return best_category


class SecureStorage:
    """Encrypted storage for submissions."""

    def __init__(self, storage_path: Path):
        self.path = storage_path
        self.path.mkdir(parents=True, exist_ok=True)

    def store(self, submission_id: str, content: bytes,
              encryption_key: bytes = None) -> tuple[bool, bool]:
        """Store content, optionally encrypted. Returns (stored, encrypted)."""
        encrypted = False
        if encryption_key:
            content = encrypt_data(content, encryption_key)
            encrypted = True

        file_path = self.path / f"{submission_id}.enc"
        file_path.write_bytes(content)
        return True, encrypted

    def retrieve(self, submission_id: str,
                 encryption_key: bytes = None) -> bytes | None:
        """Retrieve stored content."""
        file_path = self.path / f"{submission_id}.enc"
        if not file_path.exists():
            return None

        content = file_path.read_bytes()
        if encryption_key:
            content = decrypt_data(content, encryption_key)
        return content

    def delete(self, submission_id: str) -> bool:
        """Securely delete a submission."""
        file_path = self.path / f"{submission_id}.enc"
        if file_path.exists():
            # Overwrite with random bytes before deleting
            size = file_path.stat().st_size
            file_path.write_bytes(b"\x00" * size)
            file_path.unlink()
            return True
        return False


class WhistleblowerIntakePipeline:
    """Full secure intake pipeline."""

    def __init__(self, config: dict = None, storage_path: Path = None):
        self.config = config or {}
        self.sanitizer = ContentSanitizer()
        self.classifier = PriorityClassifier()
        self.storage = SecureStorage(storage_path or Path("./secure_intake"))
        self.audit = AuditTrail("whistleblower_intake")
        self.submissions: dict[str, SecureSubmission] = {}

    async def receive(self, content: str | bytes,
                      encryption_key: bytes = None) -> tuple[SecureSubmission, SubmissionAcknowledgment]:
        """Receive and securely process a submission."""
        start_time = datetime.utcnow()

        # Convert to bytes
        if isinstance(content, str):
            text_content = content
            content_bytes = content.encode("utf-8")
        else:
            text_content = content.decode("utf-8", errors="ignore")
            content_bytes = content

        # Sanitize
        sanitized_text, stripped = self.sanitizer.sanitize(text_content)
        sanitized_bytes = sanitized_text.encode("utf-8")

        # Hash before encryption
        content_hash = hash_data(sanitized_bytes)

        # Classify
        priority = self.classifier.classify_priority(sanitized_text)
        category = self.classifier.classify_category(sanitized_text)

        # Generate IDs
        submission_id = str(uuid.uuid4())[:12]
        receipt_code = hashlib.sha256(
            f"{submission_id}{content_hash}".encode()
        ).hexdigest()[:16].upper()

        # Store
        stored, encrypted = self.storage.store(
            submission_id, sanitized_bytes, encryption_key,
        )

        submission = SecureSubmission(
            submission_id=submission_id,
            content_hash=content_hash,
            encrypted=encrypted,
            metadata_stripped=True,
            received_at=datetime.utcnow(),
            word_count=len(sanitized_text.split()),
            status=SubmissionStatus.RECEIVED,
            priority=priority,
            category=category,
            verification_hash=receipt_code,
        )

        acknowledgment = SubmissionAcknowledgment(
            submission_id=submission_id,
            receipt_code=receipt_code,
            received_at=submission.received_at,
            content_hash=content_hash,
            status=SubmissionStatus.RECEIVED,
        )

        self.submissions[submission_id] = submission

        duration = (datetime.utcnow() - start_time).total_seconds() * 1000
        self.audit.log(
            operation="receive_submission",
            category=AuditCategory.DATA_INGESTION,
            input_summary=f"Submission received ({len(sanitized_text)} chars)",
            output_summary=f"ID: {submission_id}, priority: {priority.value}",
            duration_ms=duration,
        )

        return submission, acknowledgment

    async def update_status(self, submission_id: str,
                            new_status: SubmissionStatus) -> bool:
        if submission_id in self.submissions:
            self.submissions[submission_id].status = new_status
            return True
        return False

    async def generate_report(self) -> IntakeReport:
        """Generate intake summary report."""
        by_status: dict[str, int] = {}
        by_priority: dict[str, int] = {}
        by_category: dict[str, int] = {}
        oldest_unreviewed = None

        for sub in self.submissions.values():
            by_status[sub.status.value] = by_status.get(sub.status.value, 0) + 1
            by_priority[sub.priority.value] = by_priority.get(sub.priority.value, 0) + 1
            by_category[sub.category.value] = by_category.get(sub.category.value, 0) + 1

            if sub.status == SubmissionStatus.RECEIVED:
                if oldest_unreviewed is None or sub.received_at < oldest_unreviewed:
                    oldest_unreviewed = sub.received_at

        return IntakeReport(
            total_submissions=len(self.submissions),
            by_status=by_status,
            by_priority=by_priority,
            by_category=by_category,
            oldest_unreviewed=oldest_unreviewed,
        )
