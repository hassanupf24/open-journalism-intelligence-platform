"""Whistleblower Intake Agent."""

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
import uuid
from core.security import encrypt_data, hash_data, MetadataStripper


@dataclass
class SecureSubmission:
    submission_id: str
    content_hash: str
    encrypted: bool
    metadata_stripped: bool
    received_at: datetime
    word_count: int


class WhistleblowerIntakeAgent:
    """Secure intake with encryption and metadata stripping."""
    
    def __init__(self, storage_path: Path = None):
        self.storage_path = storage_path or Path("./secure_intake")
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.stripper = MetadataStripper()
        self.submissions: dict[str, SecureSubmission] = {}
    
    async def receive_submission(self, content: str | bytes,
                                encryption_key: bytes = None) -> SecureSubmission:
        if isinstance(content, str):
            content = content.encode()
        
        # Strip metadata from text
        if isinstance(content, bytes):
            text = content.decode('utf-8', errors='ignore')
            stripped_text, _ = self.stripper.strip_text(text)
            content = stripped_text.encode()
        
        # Hash content before encryption
        content_hash = hash_data(content)
        
        # Encrypt if key provided
        encrypted = False
        if encryption_key:
            content = encrypt_data(content, encryption_key)
            encrypted = True
        
        submission = SecureSubmission(
            submission_id=str(uuid.uuid4())[:12],
            content_hash=content_hash,
            encrypted=encrypted,
            metadata_stripped=True,
            received_at=datetime.utcnow(),
            word_count=len(stripped_text.split()) if 'stripped_text' in dir() else 0,
        )
        
        # Store encrypted content
        (self.storage_path / f"{submission.submission_id}.enc").write_bytes(content)
        self.submissions[submission.submission_id] = submission
        
        return submission
    
    async def verify_submission(self, submission_id: str) -> bool:
        return submission_id in self.submissions
