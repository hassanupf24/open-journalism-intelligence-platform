"""FOIA Assistant Tests."""
import pytest
from agents.foia_assistant.schemas import FOIARequest, RequestStatus, Agency, Jurisdiction
from agents.foia_assistant.pipeline import FOIAStateMachine, FOIAPipeline


class TestFOIAStateMachine:
    def test_valid_transition(self):
        sm = FOIAStateMachine()
        assert sm.can_transition(RequestStatus.DRAFT, RequestStatus.SUBMITTED)
        assert not sm.can_transition(RequestStatus.DRAFT, RequestStatus.COMPLETE)


class TestFOIAPipeline:
    def test_create_request(self):
        pipeline = FOIAPipeline()
        request = pipeline.create_request(
            "Test records", "Test Agency", ["Document 1"]
        )
        assert request.status == RequestStatus.DRAFT
        assert "Document 1" in request.draft_letter
