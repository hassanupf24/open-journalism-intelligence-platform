"""Metadata Stripper - Remove identifying metadata from files."""

from dataclasses import dataclass
from pathlib import Path
from typing import Any
import re


@dataclass
class StrippingResult:
    original_size: int
    stripped_size: int
    metadata_removed: list[str]
    warnings: list[str]


class MetadataStripper:
    """Strip identifying metadata from documents for source protection."""
    
    # Metadata fields to remove
    SENSITIVE_FIELDS = [
        "author", "creator", "producer", "title", "subject",
        "created", "modified", "last_modified_by", "company",
        "manager", "revision", "keywords", "comments",
    ]
    
    def strip_text(self, text: str) -> tuple[str, list[str]]:
        """Remove potential identifying patterns from text."""
        removed = []
        result = text
        
        # Remove email addresses
        email_pattern = r'[\w.+-]+@[\w-]+\.[\w.-]+'
        emails = re.findall(email_pattern, result)
        if emails:
            result = re.sub(email_pattern, '[EMAIL REDACTED]', result)
            removed.append(f"Emails: {len(emails)}")
        
        # Remove phone numbers
        phone_pattern = r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b'
        phones = re.findall(phone_pattern, result)
        if phones:
            result = re.sub(phone_pattern, '[PHONE REDACTED]', result)
            removed.append(f"Phone numbers: {len(phones)}")
        
        # Remove IP addresses
        ip_pattern = r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b'
        ips = re.findall(ip_pattern, result)
        if ips:
            result = re.sub(ip_pattern, '[IP REDACTED]', result)
            removed.append(f"IP addresses: {len(ips)}")
        
        return result, removed
    
    def strip_file(self, file_path: Path) -> StrippingResult:
        """Strip metadata from a file."""
        original_size = file_path.stat().st_size
        metadata_removed = []
        warnings = []
        
        suffix = file_path.suffix.lower()
        
        if suffix in ['.txt', '.md', '.csv']:
            content = file_path.read_text()
            stripped, removed = self.strip_text(content)
            file_path.write_text(stripped)
            metadata_removed.extend(removed)
        else:
            warnings.append(f"Full metadata stripping not implemented for {suffix}")
        
        return StrippingResult(
            original_size=original_size,
            stripped_size=file_path.stat().st_size,
            metadata_removed=metadata_removed,
            warnings=warnings,
        )
