"""Document Store - File-based document storage with versioning."""

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import json
import hashlib
import shutil


@dataclass
class StoredDocument:
    doc_id: str
    filename: str
    content_hash: str
    version: int
    created_at: datetime
    metadata: dict


class DocumentStore:
    """Versioned document storage."""
    
    def __init__(self, base_path: Path):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)
        self._index_path = self.base_path / "index.json"
        self._index = self._load_index()
    
    def _load_index(self) -> dict:
        if self._index_path.exists():
            return json.loads(self._index_path.read_text())
        return {"documents": {}}
    
    def _save_index(self):
        self._index_path.write_text(json.dumps(self._index, indent=2, default=str))
    
    def store(self, doc_id: str, content: bytes, filename: str, metadata: dict = None) -> StoredDocument:
        content_hash = hashlib.sha256(content).hexdigest()
        version = self._index["documents"].get(doc_id, {}).get("version", 0) + 1
        
        doc_dir = self.base_path / doc_id
        doc_dir.mkdir(exist_ok=True)
        (doc_dir / f"v{version}_{filename}").write_bytes(content)
        
        doc = StoredDocument(doc_id=doc_id, filename=filename, content_hash=content_hash,
                             version=version, created_at=datetime.utcnow(), metadata=metadata or {})
        self._index["documents"][doc_id] = {"version": version, "hash": content_hash,
                                             "filename": filename, "metadata": metadata or {}}
        self._save_index()
        return doc
    
    def retrieve(self, doc_id: str, version: int = None) -> bytes | None:
        if doc_id not in self._index["documents"]:
            return None
        info = self._index["documents"][doc_id]
        v = version or info["version"]
        path = self.base_path / doc_id / f"v{v}_{info['filename']}"
        return path.read_bytes() if path.exists() else None
    
    def list_documents(self) -> list[str]:
        return list(self._index["documents"].keys())
