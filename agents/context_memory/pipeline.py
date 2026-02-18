"""Context Memory Pipeline - Persistent investigation context management."""

from datetime import datetime
import uuid

from loguru import logger
from core.explainability import AuditTrail, AuditCategory
from agents.context_memory.schemas import (
    ContextEntry, InvestigationContext, SearchResult, ContextType,
)


class ContextIndex:
    """In-memory index for fast context search."""

    def __init__(self):
        self._entries: dict[str, ContextEntry] = {}
        self._tag_index: dict[str, set[str]] = {}  # tag -> entry_ids
        self._word_index: dict[str, set[str]] = {}  # word -> entry_ids

    def add(self, entry: ContextEntry):
        self._entries[entry.entry_id] = entry
        for tag in entry.tags:
            self._tag_index.setdefault(tag.lower(), set()).add(entry.entry_id)
        for word in entry.title.lower().split() + entry.content.lower().split()[:50]:
            if len(word) > 3:
                self._word_index.setdefault(word, set()).add(entry.entry_id)

    def remove(self, entry_id: str):
        if entry_id in self._entries:
            del self._entries[entry_id]

    def search(self, query: str, max_results: int = 25) -> list[SearchResult]:
        """Search across all indexed entries."""
        results = []
        query_lower = query.lower()
        query_words = set(query_lower.split())

        scored: dict[str, float] = {}

        # Tag search
        for word in query_words:
            for tag, entry_ids in self._tag_index.items():
                if word in tag or tag in word:
                    for eid in entry_ids:
                        scored[eid] = scored.get(eid, 0) + 0.5

        # Word search
        for word in query_words:
            if word in self._word_index:
                for eid in self._word_index[word]:
                    scored[eid] = scored.get(eid, 0) + 0.3

        # Title match
        for eid, entry in self._entries.items():
            if query_lower in entry.title.lower():
                scored[eid] = scored.get(eid, 0) + 0.8

        # Sort by score
        sorted_ids = sorted(scored.keys(), key=lambda x: scored[x], reverse=True)

        for eid in sorted_ids[:max_results]:
            entry = self._entries[eid]
            results.append(SearchResult(
                entry=entry,
                relevance_score=min(1.0, scored[eid]),
                matched_on="combined",
            ))

        return results


class AutoLinker:
    """Automatically detect and create links between context entries."""

    def find_links(self, new_entry: ContextEntry,
                   existing_entries: list[ContextEntry],
                   threshold: float = 0.7) -> list[str]:
        """Find entries that should be linked to the new entry."""
        links = []
        new_words = set(new_entry.content.lower().split())
        new_tags = set(t.lower() for t in new_entry.tags)

        for entry in existing_entries:
            if entry.entry_id == new_entry.entry_id:
                continue

            existing_words = set(entry.content.lower().split())
            existing_tags = set(t.lower() for t in entry.tags)

            # Tag overlap
            tag_overlap = len(new_tags & existing_tags) / max(len(new_tags | existing_tags), 1)

            # Word overlap
            word_overlap = len(new_words & existing_words) / max(len(new_words | existing_words), 1)

            score = tag_overlap * 0.6 + word_overlap * 0.4
            if score >= threshold:
                links.append(entry.entry_id)

        return links


class ContextMemoryPipeline:
    """Full context memory pipeline."""

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.index = ContextIndex()
        self.auto_linker = AutoLinker()
        self.audit = AuditTrail("context_memory")
        self.investigations: dict[str, InvestigationContext] = {}

    async def create_investigation(self, title: str) -> InvestigationContext:
        """Create a new investigation context."""
        inv = InvestigationContext(
            investigation_id=str(uuid.uuid4())[:8],
            title=title,
            entries=[],
        )
        self.investigations[inv.investigation_id] = inv
        return inv

    async def add_entry(self, investigation_id: str,
                        context_type: ContextType,
                        title: str,
                        content: str,
                        tags: list[str] = None,
                        source_agent: str = "",
                        importance: float = 0.5) -> ContextEntry:
        """Add a context entry to an investigation."""
        entry = ContextEntry(
            entry_id=str(uuid.uuid4())[:8],
            context_type=context_type,
            title=title,
            content=content,
            tags=tags or [],
            source_agent=source_agent,
            importance=importance,
        )

        # Auto-link
        inv = self.investigations.get(investigation_id)
        if inv:
            links = self.auto_linker.find_links(entry, inv.entries)
            entry.related_entries = links
            inv.entries.append(entry)
            inv.last_updated = datetime.utcnow()

        # Index
        self.index.add(entry)

        self.audit.log(
            operation="add_entry",
            category=AuditCategory.DATA_INGESTION,
            input_summary=f"Entry: {title} ({context_type.value})",
            output_summary=f"Linked to {len(entry.related_entries)} existing entries",
            duration_ms=0,
        )

        return entry

    async def search(self, query: str,
                     investigation_id: str = None,
                     max_results: int = 25) -> list[SearchResult]:
        """Search across context memory."""
        results = self.index.search(query, max_results)

        # Filter by investigation if specified
        if investigation_id and investigation_id in self.investigations:
            inv_entry_ids = {e.entry_id for e in self.investigations[investigation_id].entries}
            results = [r for r in results if r.entry.entry_id in inv_entry_ids]

        return results

    async def get_investigation_summary(self, investigation_id: str) -> str:
        """Get a summary of an investigation's context."""
        inv = self.investigations.get(investigation_id)
        if not inv:
            return "Investigation not found"

        lines = [
            f"# {inv.title}",
            f"Status: {inv.status}",
            f"Entries: {len(inv.entries)}",
            f"Last Updated: {inv.last_updated.isoformat()}",
            "",
            "## Entries by Type:",
        ]

        by_type: dict[str, int] = {}
        for entry in inv.entries:
            by_type[entry.context_type.value] = by_type.get(entry.context_type.value, 0) + 1
        for ctype, count in sorted(by_type.items()):
            lines.append(f"  - {ctype}: {count}")

        if inv.entries:
            lines.append("\n## Recent Entries:")
            for entry in sorted(inv.entries, key=lambda e: e.created_at, reverse=True)[:5]:
                lines.append(f"  - [{entry.context_type.value}] {entry.title}")

        return "\n".join(lines)
