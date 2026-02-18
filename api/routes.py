"""OJIP API Routes - All endpoint definitions."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


# ─── Health ─────────────────────────────────────────────
health_router = APIRouter()

@health_router.get("/health")
async def health_check():
    return {"status": "healthy", "platform": "OJIP", "version": "1.0.0", "timestamp": datetime.utcnow().isoformat()}


# ─── Request/Response Models ────────────────────────────
class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1)
    max_results: int = Field(10, ge=1, le=100)

class TextAnalysisRequest(BaseModel):
    text: str = Field(..., min_length=10)
    sources: list[str] = Field(default_factory=list)

class InvestigateRequest(BaseModel):
    entity_name: str = Field(..., min_length=1)
    jurisdiction: str = ""
    max_depth: int = Field(3, ge=1, le=10)

class ClaimRequest(BaseModel):
    claim: str = Field(..., min_length=5)
    source_url: str = ""
    platform: str = "unknown"

class InterviewPrepRequest(BaseModel):
    subject_name: str = Field(..., min_length=1)
    topics: list[str] = Field(default_factory=list)
    background_docs: list[str] = Field(default_factory=list)

class AngleRequest(BaseModel):
    topic: str = Field(..., min_length=1)
    context: str = ""
    count: int = Field(5, ge=1, le=20)

class RegionRequest(BaseModel):
    region: str = Field(..., min_length=1)

class StoryRegistration(BaseModel):
    story_title: str = Field(..., min_length=1)

class ImpactRecordRequest(BaseModel):
    story_id: str
    impact_type: str
    impact_level: str
    description: str
    evidence_urls: list[str] = Field(default_factory=list)

class ContextEntryRequest(BaseModel):
    investigation_id: str
    context_type: str = "note"
    title: str
    content: str
    tags: list[str] = Field(default_factory=list)

class InvestigationRequest(BaseModel):
    title: str = Field(..., min_length=1)

class SubmissionRequest(BaseModel):
    content: str = Field(..., min_length=10)


# ─── Source Scout ───────────────────────────────────────
source_scout_router = APIRouter()

@source_scout_router.post("/search")
async def search_sources(request: SearchRequest):
    from agents.source_scout import SourceScoutAgent
    agent = SourceScoutAgent()
    result = await agent.discover_sources(request.query, request.max_results)
    return {"query": request.query, "sources": result.sources if hasattr(result, 'sources') else [], "count": request.max_results}


# ─── Fact Check Sentinel ───────────────────────────────
fact_check_router = APIRouter()

@fact_check_router.post("/verify")
async def verify_claim(request: ClaimRequest):
    from agents.fact_check_sentinel import FactCheckSentinelAgent
    agent = FactCheckSentinelAgent()
    result = await agent.check_claim(request.claim)
    return {"claim": request.claim, "result": result}


# ─── Document Whisperer ────────────────────────────────
document_whisperer_router = APIRouter()

@document_whisperer_router.post("/analyze")
async def analyze_document(request: TextAnalysisRequest):
    from agents.document_whisperer.pipeline import DocumentWhispererPipeline
    pipeline = DocumentWhispererPipeline()
    # For text-based analysis (file upload would use different endpoint)
    return {"text_length": len(request.text), "status": "Use file upload endpoint for document processing"}

@document_whisperer_router.get("/status")
async def document_status():
    return {"agent": "document_whisperer", "status": "available"}


# ─── Money Trail ───────────────────────────────────────
money_trail_router = APIRouter()

@money_trail_router.post("/investigate")
async def investigate_entity(request: InvestigateRequest):
    from agents.money_trail.pipeline import MoneyTrailPipeline
    pipeline = MoneyTrailPipeline()
    result = await pipeline.investigate(
        request.entity_name, request.jurisdiction, request.max_depth,
    )
    return {
        "entity_name": result["entity_name"],
        "entities_found": len(result["entities"]),
        "relationships": len(result["relationships"]),
        "mermaid_diagram": result["mermaid_diagram"],
    }


# ─── Misinformation Tracker ───────────────────────────
misinformation_router = APIRouter()

@misinformation_router.post("/track")
async def track_claim(request: ClaimRequest):
    from agents.misinformation_tracker.pipeline import MisinformationTrackerPipeline
    pipeline = MisinformationTrackerPipeline()
    result = await pipeline.process_claim(
        request.claim, request.source_url, request.platform,
    )
    narrative = result["narrative"]
    return {
        "narrative_id": narrative.narrative_id,
        "is_new": result["is_new"],
        "variants": len(narrative.variants),
        "mutations": len(result["mutations"]),
    }


# ─── Ethics & Bias Auditor ────────────────────────────
ethics_auditor_router = APIRouter()

@ethics_auditor_router.post("/audit")
async def audit_text(request: TextAnalysisRequest):
    from agents.ethics_bias_auditor.pipeline import EthicsBiasAuditorPipeline
    pipeline = EthicsBiasAuditorPipeline()
    result = await pipeline.audit_text(request.text, request.sources)
    return {
        "overall_score": result.overall_score,
        "source_diversity": result.source_diversity_score,
        "perspective_balance": result.perspective_balance_score,
        "language_neutrality": result.language_neutrality_score,
        "issues_count": len(result.issues),
        "issues": [
            {"type": i.issue_type.value, "severity": i.severity.value, "description": i.description, "suggestion": i.suggestion}
            for i in result.issues
        ],
        "recommendations": result.recommendations,
    }


# ─── Interview Intelligence ───────────────────────────
interview_router = APIRouter()

@interview_router.post("/prepare")
async def prepare_interview(request: InterviewPrepRequest):
    from agents.interview_intelligence.pipeline import InterviewIntelligencePipeline
    pipeline = InterviewIntelligencePipeline()
    brief = await pipeline.prepare(
        request.subject_name, request.background_docs, request.topics,
    )
    return {
        "subject": brief.subject_name,
        "questions": [
            {"question": q.question, "type": q.question_type.value, "priority": q.priority, "topic": q.topic}
            for q in brief.questions
        ],
        "timeline_events": len(brief.timeline),
        "contradictions": len(brief.potential_contradictions),
    }


# ─── Legal Radar ──────────────────────────────────────
legal_radar_router = APIRouter()

@legal_radar_router.post("/search")
async def search_cases(request: SearchRequest):
    from agents.legal_radar.pipeline import LegalRadarPipeline
    pipeline = LegalRadarPipeline()
    cases = await pipeline.search_cases(request.query)
    return {
        "query": request.query,
        "cases": [
            {"case_id": c.case_id, "title": c.title, "type": c.case_type.value, "status": c.status.value, "court": c.court}
            for c in cases
        ],
    }


# ─── Local News Gap Finder ────────────────────────────
gap_finder_router = APIRouter()

@gap_finder_router.post("/analyze")
async def analyze_region(request: RegionRequest):
    from agents.local_news_gap_finder.pipeline import LocalNewsGapFinderPipeline
    pipeline = LocalNewsGapFinderPipeline()
    analysis = await pipeline.analyze_region(request.region)
    return {
        "region": analysis.region,
        "coverage_score": analysis.coverage_score,
        "gaps": [
            {"type": g.gap_type.value, "severity": g.severity_score, "issues": g.relevant_issues, "story_ideas": g.story_opportunities}
            for g in analysis.gaps
        ],
        "top_issues": analysis.top_issues,
    }


# ─── Story Angle Generator ────────────────────────────
story_angle_router = APIRouter()

@story_angle_router.post("/generate")
async def generate_angles(request: AngleRequest):
    from agents.story_angle_generator.pipeline import StoryAngleGeneratorPipeline
    pipeline = StoryAngleGeneratorPipeline()
    angle_set = await pipeline.generate(request.topic, request.context, request.count)
    return {
        "topic": angle_set.topic,
        "angles": [
            {"headline": a.headline, "type": a.angle_type.value, "uniqueness": a.uniqueness_score,
             "data_hooks": a.data_hooks, "sources": a.potential_sources, "questions": a.key_questions}
            for a in angle_set.angles
        ],
    }


# ─── Context Memory ───────────────────────────────────
context_memory_router = APIRouter()

@context_memory_router.post("/investigations")
async def create_investigation(request: InvestigationRequest):
    from agents.context_memory.pipeline import ContextMemoryPipeline
    pipeline = ContextMemoryPipeline()
    inv = await pipeline.create_investigation(request.title)
    return {"investigation_id": inv.investigation_id, "title": inv.title}

@context_memory_router.post("/entries")
async def add_context_entry(request: ContextEntryRequest):
    from agents.context_memory.pipeline import ContextMemoryPipeline
    from agents.context_memory.schemas import ContextType
    pipeline = ContextMemoryPipeline()
    entry = await pipeline.add_entry(
        request.investigation_id,
        ContextType(request.context_type),
        request.title, request.content, request.tags,
    )
    return {"entry_id": entry.entry_id, "linked_entries": len(entry.related_entries)}

@context_memory_router.get("/search")
async def search_context(query: str):
    from agents.context_memory.pipeline import ContextMemoryPipeline
    pipeline = ContextMemoryPipeline()
    results = await pipeline.search(query)
    return {"query": query, "results": len(results)}


# ─── Impact Tracker ───────────────────────────────────
impact_tracker_router = APIRouter()

@impact_tracker_router.post("/stories")
async def register_story(request: StoryRegistration):
    from agents.impact_tracker.pipeline import ImpactTrackerPipeline
    pipeline = ImpactTrackerPipeline()
    report = await pipeline.register_story(request.story_title)
    return {"story_id": report.story_id, "title": report.story_title}

@impact_tracker_router.post("/impacts")
async def record_impact(request: ImpactRecordRequest):
    from agents.impact_tracker.pipeline import ImpactTrackerPipeline
    from agents.impact_tracker.schemas import ImpactType, ImpactLevel
    pipeline = ImpactTrackerPipeline()
    event = await pipeline.record_impact(
        request.story_id,
        ImpactType(request.impact_type),
        ImpactLevel(request.impact_level),
        request.description,
        request.evidence_urls,
    )
    return {"event_id": event.event_id, "story_id": event.story_id}


# ─── FOIA Assistant ───────────────────────────────────
foia_router = APIRouter()

@foia_router.post("/generate")
async def generate_foia(request: TextAnalysisRequest):
    from agents.foia_assistant import FOIAAssistantAgent
    agent = FOIAAssistantAgent()
    return {"status": "available", "description": "FOIA request generation"}


# ─── Beat Monitor ─────────────────────────────────────
beat_monitor_router = APIRouter()

@beat_monitor_router.get("/status")
async def beat_monitor_status():
    return {"agent": "beat_monitor", "status": "available"}


# ─── Whistleblower Intake ─────────────────────────────
whistleblower_router = APIRouter()

@whistleblower_router.post("/submit")
async def submit_tip(request: SubmissionRequest):
    from agents.whistleblower_intake.pipeline import WhistleblowerIntakePipeline
    pipeline = WhistleblowerIntakePipeline()
    submission, ack = await pipeline.receive(request.content)
    return {
        "submission_id": ack.submission_id,
        "receipt_code": ack.receipt_code,
        "status": ack.status.value,
        "priority": submission.priority.value,
        "category": submission.category.value,
    }
