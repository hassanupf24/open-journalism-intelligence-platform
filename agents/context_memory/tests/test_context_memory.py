"""Tests for Context Memory Agent."""

import pytest
import asyncio
from agents.context_memory.schemas import ContextEntry, InvestigationContext, ContextType
from agents.context_memory.pipeline import ContextIndex, AutoLinker, ContextMemoryPipeline


class TestContextSchemas:
    def test_context_entry(self):
        entry = ContextEntry(
            entry_id="e1", context_type=ContextType.ENTITY,
            title="Test Entity", content="Description",
            tags=["person", "politics"],
        )
        assert entry.context_type == ContextType.ENTITY
        assert "person" in entry.tags


class TestContextIndex:
    def test_add_and_search(self):
        index = ContextIndex()
        entry = ContextEntry(
            entry_id="e1", context_type=ContextType.ENTITY,
            title="Mayor Johnson", content="City mayor involved in scandal",
            tags=["politics", "city"],
        )
        index.add(entry)
        results = index.search("mayor")
        assert len(results) > 0
        assert results[0].entry.entry_id == "e1"

    def test_tag_search(self):
        index = ContextIndex()
        entry = ContextEntry(
            entry_id="e1", context_type=ContextType.LEAD,
            title="Financial Lead", content="Money trail",
            tags=["finance", "corruption"],
        )
        index.add(entry)
        results = index.search("corruption")
        assert len(results) > 0

    def test_empty_search(self):
        index = ContextIndex()
        results = index.search("nonexistent")
        assert len(results) == 0


class TestAutoLinker:
    def test_find_links(self):
        linker = AutoLinker()
        existing = [
            ContextEntry("e1", ContextType.ENTITY, "Company A", "Details about Company A", ["finance"]),
            ContextEntry("e2", ContextType.ENTITY, "Company B", "Details about Company B", ["technology"]),
        ]
        new_entry = ContextEntry("e3", ContextType.CONNECTION, "New Lead", "Finance connection", ["finance"])
        links = linker.find_links(new_entry, existing, threshold=0.3)
        assert "e1" in links  # Should link to finance-related entry


class TestContextMemoryPipeline:
    def test_create_and_add(self):
        pipeline = ContextMemoryPipeline()
        inv = asyncio.get_event_loop().run_until_complete(
            pipeline.create_investigation("Test Investigation")
        )
        assert inv.title == "Test Investigation"

        entry = asyncio.get_event_loop().run_until_complete(
            pipeline.add_entry(
                inv.investigation_id, ContextType.NOTE,
                "Test Note", "Content", tags=["test"],
            )
        )
        assert entry.entry_id is not None
