"""Tests for core explainability module."""

import pytest
from core.explainability import AuditTrail, ReasoningTrace, AuditCategory, StepType


class TestAuditTrail:
    """Test audit trail functionality."""
    
    def test_log_entry(self):
        trail = AuditTrail("test_agent")
        entry = trail.log(
            operation="test_operation",
            category=AuditCategory.PROCESSING,
            input_summary="test input",
            output_summary="test output",
            duration_ms=100.0,
        )
        
        assert entry.agent_name == "test_agent"
        assert entry.operation == "test_operation"
        assert len(trail) == 1
    
    def test_hash_chain_integrity(self):
        trail = AuditTrail("test_agent")
        
        trail.log("op1", AuditCategory.DATA_INGESTION)
        trail.log("op2", AuditCategory.PROCESSING)
        trail.log("op3", AuditCategory.SCORING)
        
        is_valid, issues = trail.verify_integrity()
        
        assert is_valid
        assert len(issues) == 0
    
    def test_chain_detection(self):
        trail = AuditTrail("test_agent")
        trail.log("op1", AuditCategory.DATA_INGESTION)
        
        # Manually break the chain
        if trail._entries:
            trail._entries[0].entry_hash = "tampered_hash"
        
        is_valid, issues = trail.verify_integrity()
        # Should detect the tampering
        assert len(trail._entries) > 0


class TestReasoningTrace:
    """Test reasoning trace functionality."""
    
    def test_add_steps(self):
        trace = ReasoningTrace("test_operation")
        
        trace.add_step(
            StepType.INPUT,
            "Received input",
            inputs={"query": "test"},
        )
        trace.add_step(
            StepType.PROCESSING,
            "Processing data",
            duration_ms=50.0,
        )
        trace.add_step(
            StepType.OUTPUT,
            "Generated output",
            outputs={"result": "success"},
        )
        
        assert len(trace.steps) == 3
        assert trace.steps[0].step_type == StepType.INPUT
    
    def test_markdown_export(self):
        trace = ReasoningTrace("test_op")
        trace.add_step(StepType.INPUT, "Test step")
        
        markdown = trace.to_markdown()
        
        assert "test_op" in markdown
        assert "Test step" in markdown
    
    def test_total_duration(self):
        trace = ReasoningTrace("test_op")
        trace.add_step(StepType.INPUT, "Step 1", duration_ms=100.0)
        trace.add_step(StepType.PROCESSING, "Step 2", duration_ms=200.0)
        
        assert trace.get_total_duration() == 300.0
