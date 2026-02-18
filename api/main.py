"""OJIP Main API Application - FastAPI entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routes import (
    source_scout_router,
    fact_check_router,
    document_whisperer_router,
    money_trail_router,
    misinformation_router,
    ethics_auditor_router,
    interview_router,
    legal_radar_router,
    gap_finder_router,
    story_angle_router,
    context_memory_router,
    impact_tracker_router,
    foia_router,
    beat_monitor_router,
    whistleblower_router,
    health_router,
)

app = FastAPI(
    title="OpenJournalism Intelligence Platform",
    description=(
        "AI-powered tools for investigative journalism. "
        "15 specialized agents for source discovery, fact-checking, "
        "document analysis, financial investigation, and more."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register all routers
app.include_router(health_router, tags=["Health"])
app.include_router(source_scout_router, prefix="/api/v1/source-scout", tags=["Source Scout"])
app.include_router(fact_check_router, prefix="/api/v1/fact-check", tags=["Fact Check Sentinel"])
app.include_router(document_whisperer_router, prefix="/api/v1/documents", tags=["Document Whisperer"])
app.include_router(money_trail_router, prefix="/api/v1/money-trail", tags=["Money Trail"])
app.include_router(misinformation_router, prefix="/api/v1/misinformation", tags=["Misinformation Tracker"])
app.include_router(ethics_auditor_router, prefix="/api/v1/ethics-audit", tags=["Ethics & Bias Auditor"])
app.include_router(interview_router, prefix="/api/v1/interview", tags=["Interview Intelligence"])
app.include_router(legal_radar_router, prefix="/api/v1/legal", tags=["Legal Radar"])
app.include_router(gap_finder_router, prefix="/api/v1/gap-finder", tags=["Local News Gap Finder"])
app.include_router(story_angle_router, prefix="/api/v1/story-angles", tags=["Story Angle Generator"])
app.include_router(context_memory_router, prefix="/api/v1/context", tags=["Context Memory"])
app.include_router(impact_tracker_router, prefix="/api/v1/impact", tags=["Impact Tracker"])
app.include_router(foia_router, prefix="/api/v1/foia", tags=["FOIA Assistant"])
app.include_router(beat_monitor_router, prefix="/api/v1/beat-monitor", tags=["Beat Monitor"])
app.include_router(whistleblower_router, prefix="/api/v1/whistleblower", tags=["Whistleblower Intake"])
