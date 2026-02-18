"""OJIP Test Suite - Integration tests for core modules and all agents."""

import pytest
from datetime import datetime


class TestCoreImports:
    """Test that all core modules can be imported."""
    
    def test_import_ingestion(self):
        from core.ingestion import CrossrefClient, OpenAlexClient, CourtRecordsClient
        assert CrossrefClient is not None
        assert OpenAlexClient is not None
        assert CourtRecordsClient is not None
    
    def test_import_nlp(self):
        from core.nlp import EntityExtractor, TextProcessor, ClaimExtractor
        assert EntityExtractor is not None
        assert TextProcessor is not None
        assert ClaimExtractor is not None
    
    def test_import_scoring(self):
        from core.scoring import CredibilityScorer, RelevanceScorer, CompositeScorer
        assert CredibilityScorer is not None
        assert RelevanceScorer is not None
        assert CompositeScorer is not None
    
    def test_import_explainability(self):
        from core.explainability import AuditTrail, ReasoningTrace
        assert AuditTrail is not None
        assert ReasoningTrace is not None
    
    def test_import_storage(self):
        from core.storage import Database, DocumentStore
        assert Database is not None
        assert DocumentStore is not None
    
    def test_import_security(self):
        from core.security import encrypt_data, decrypt_data, hash_data
        assert encrypt_data is not None
        assert decrypt_data is not None
        assert hash_data is not None


class TestAgentImports:
    """Test that all agents can be imported."""
    
    def test_import_all_agents(self):
        from agents import (
            SourceScoutAgent,
            FOIAAssistantAgent,
            FactCheckSentinelAgent,
            BeatMonitorAgent,
            DocumentWhispererAgent,
            MisinformationTrackerAgent,
            MoneyTrailAgent,
            LegalRadarAgent,
            WhistleblowerIntakeAgent,
            InterviewIntelligenceAgent,
            LocalNewsGapFinderAgent,
            StoryAngleGeneratorAgent,
            EthicsBiasAuditorAgent,
            ContextMemoryAgent,
            ImpactTrackerAgent,
        )
        
        assert SourceScoutAgent is not None
        assert FOIAAssistantAgent is not None
        assert FactCheckSentinelAgent is not None
        assert BeatMonitorAgent is not None
        assert DocumentWhispererAgent is not None
        assert MisinformationTrackerAgent is not None
        assert MoneyTrailAgent is not None
        assert LegalRadarAgent is not None
        assert WhistleblowerIntakeAgent is not None
        assert InterviewIntelligenceAgent is not None
        assert LocalNewsGapFinderAgent is not None
        assert StoryAngleGeneratorAgent is not None
        assert EthicsBiasAuditorAgent is not None
        assert ContextMemoryAgent is not None
        assert ImpactTrackerAgent is not None


class TestPipelineImports:
    """Test that all pipelines can be imported."""

    def test_import_document_whisperer_pipeline(self):
        from agents.document_whisperer.pipeline import DocumentWhispererPipeline
        assert DocumentWhispererPipeline is not None

    def test_import_money_trail_pipeline(self):
        from agents.money_trail.pipeline import MoneyTrailPipeline
        assert MoneyTrailPipeline is not None

    def test_import_misinformation_pipeline(self):
        from agents.misinformation_tracker.pipeline import MisinformationTrackerPipeline
        assert MisinformationTrackerPipeline is not None

    def test_import_whistleblower_pipeline(self):
        from agents.whistleblower_intake.pipeline import WhistleblowerIntakePipeline
        assert WhistleblowerIntakePipeline is not None

    def test_import_ethics_pipeline(self):
        from agents.ethics_bias_auditor.pipeline import EthicsBiasAuditorPipeline
        assert EthicsBiasAuditorPipeline is not None

    def test_import_interview_pipeline(self):
        from agents.interview_intelligence.pipeline import InterviewIntelligencePipeline
        assert InterviewIntelligencePipeline is not None

    def test_import_legal_radar_pipeline(self):
        from agents.legal_radar.pipeline import LegalRadarPipeline
        assert LegalRadarPipeline is not None

    def test_import_gap_finder_pipeline(self):
        from agents.local_news_gap_finder.pipeline import LocalNewsGapFinderPipeline
        assert LocalNewsGapFinderPipeline is not None

    def test_import_story_angle_pipeline(self):
        from agents.story_angle_generator.pipeline import StoryAngleGeneratorPipeline
        assert StoryAngleGeneratorPipeline is not None

    def test_import_context_memory_pipeline(self):
        from agents.context_memory.pipeline import ContextMemoryPipeline
        assert ContextMemoryPipeline is not None

    def test_import_impact_tracker_pipeline(self):
        from agents.impact_tracker.pipeline import ImpactTrackerPipeline
        assert ImpactTrackerPipeline is not None


class TestExplainerImports:
    """Test that all explainer modules can be imported."""

    def test_import_document_whisperer_explainer(self):
        from agents.document_whisperer.explain import DocumentWhispererExplainer
        assert DocumentWhispererExplainer is not None

    def test_import_money_trail_explainer(self):
        from agents.money_trail.explain import MoneyTrailExplainer
        assert MoneyTrailExplainer is not None

    def test_import_misinformation_explainer(self):
        from agents.misinformation_tracker.explain import MisinformationTrackerExplainer
        assert MisinformationTrackerExplainer is not None

    def test_import_whistleblower_explainer(self):
        from agents.whistleblower_intake.explain import WhistleblowerIntakeExplainer
        assert WhistleblowerIntakeExplainer is not None

    def test_import_ethics_explainer(self):
        from agents.ethics_bias_auditor.explain import EthicsBiasAuditorExplainer
        assert EthicsBiasAuditorExplainer is not None

    def test_import_interview_explainer(self):
        from agents.interview_intelligence.explain import InterviewIntelligenceExplainer
        assert InterviewIntelligenceExplainer is not None

    def test_import_legal_radar_explainer(self):
        from agents.legal_radar.explain import LegalRadarExplainer
        assert LegalRadarExplainer is not None

    def test_import_gap_finder_explainer(self):
        from agents.local_news_gap_finder.explain import LocalNewsGapFinderExplainer
        assert LocalNewsGapFinderExplainer is not None

    def test_import_story_angle_explainer(self):
        from agents.story_angle_generator.explain import StoryAngleGeneratorExplainer
        assert StoryAngleGeneratorExplainer is not None

    def test_import_context_memory_explainer(self):
        from agents.context_memory.explain import ContextMemoryExplainer
        assert ContextMemoryExplainer is not None

    def test_import_impact_tracker_explainer(self):
        from agents.impact_tracker.explain import ImpactTrackerExplainer
        assert ImpactTrackerExplainer is not None


class TestSchemaImports:
    """Test that all schemas can be imported."""

    def test_whistleblower_schemas(self):
        from agents.whistleblower_intake.schemas import SecureSubmission, TipPriority
        assert SecureSubmission is not None

    def test_ethics_schemas(self):
        from agents.ethics_bias_auditor.schemas import AuditResult, BiasIssue
        assert AuditResult is not None

    def test_interview_schemas(self):
        from agents.interview_intelligence.schemas import InterviewBrief, InterviewQuestion
        assert InterviewBrief is not None

    def test_legal_schemas(self):
        from agents.legal_radar.schemas import LegalCase, LegalTrend
        assert LegalCase is not None

    def test_gap_finder_schemas(self):
        from agents.local_news_gap_finder.schemas import CoverageGap, RegionAnalysis
        assert CoverageGap is not None

    def test_story_angle_schemas(self):
        from agents.story_angle_generator.schemas import StoryAngle, AngleSet
        assert StoryAngle is not None

    def test_context_memory_schemas(self):
        from agents.context_memory.schemas import ContextEntry, InvestigationContext
        assert ContextEntry is not None

    def test_impact_tracker_schemas(self):
        from agents.impact_tracker.schemas import ImpactEvent, StoryImpactReport
        assert ImpactEvent is not None
