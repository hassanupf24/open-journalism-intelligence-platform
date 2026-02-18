"""Context Memory Agent."""

from dataclasses import dataclass, field
from datetime import datetime
import uuid


@dataclass
class MemoryEntry:
    entry_id: str
    content: str
    topics: list[str]
    entities: list[str]
    source: str
    created_at: datetime = field(default_factory=datetime.utcnow)


class ContextMemoryAgent:
    """Session-aware memory for cross-story context."""
    
    def __init__(self):
        self.memories: list[MemoryEntry] = []
        self.entity_index: dict[str, list[str]] = {}  # entity -> entry_ids
    
    async def store(self, content: str, topics: list[str] = None,
                   entities: list[str] = None, source: str = "") -> str:
        entry = MemoryEntry(
            entry_id=str(uuid.uuid4())[:8],
            content=content,
            topics=topics or [],
            entities=entities or [],
            source=source,
        )
        self.memories.append(entry)
        
        for entity in (entities or []):
            self.entity_index.setdefault(entity.lower(), []).append(entry.entry_id)
        
        return entry.entry_id
    
    async def search(self, query: str, limit: int = 5) -> list[MemoryEntry]:
        query_lower = query.lower()
        results = []
        
        for memory in self.memories:
            if query_lower in memory.content.lower():
                results.append(memory)
            elif any(query_lower in t.lower() for t in memory.topics):
                results.append(memory)
        
        return results[:limit]
    
    async def get_entity_context(self, entity: str) -> list[MemoryEntry]:
        entry_ids = self.entity_index.get(entity.lower(), [])
        return [m for m in self.memories if m.entry_id in entry_ids]
    
    async def find_connections(self, entity1: str, entity2: str) -> list[MemoryEntry]:
        e1_ids = set(self.entity_index.get(entity1.lower(), []))
        e2_ids = set(self.entity_index.get(entity2.lower(), []))
        shared = e1_ids & e2_ids
        return [m for m in self.memories if m.entry_id in shared]
