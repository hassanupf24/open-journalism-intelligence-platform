"""Legal Radar Pipeline - Court monitoring and legal analysis."""

from datetime import datetime
import uuid

from loguru import logger

from core.ingestion import CourtRecordsClient
from core.explainability import AuditTrail, AuditCategory
from agents.legal_radar.schemas import (
    LegalCase, CaseUpdate, LegalTrend, LegalMonitorReport,
    CaseType, CaseStatus,
)


class CaseClassifier:
    """Classify legal cases by type and significance."""

    TYPE_KEYWORDS = {
        CaseType.CRIMINAL: ["criminal", "indictment", "prosecution", "felony", "misdemeanor"],
        CaseType.CIVIL: ["civil", "lawsuit", "plaintiff", "defendant", "damages"],
        CaseType.REGULATORY: ["regulatory", "compliance", "violation", "enforcement", "SEC", "FTC"],
        CaseType.ENVIRONMENTAL: ["environmental", "pollution", "EPA", "contamination", "hazardous"],
        CaseType.CONSTITUTIONAL: ["constitutional", "amendment", "rights", "freedom"],
    }

    def classify(self, title: str, summary: str = "") -> CaseType:
        text = f"{title} {summary}".lower()
        best_type = CaseType.CIVIL
        best_count = 0
        for case_type, keywords in self.TYPE_KEYWORDS.items():
            count = sum(1 for kw in keywords if kw in text)
            if count > best_count:
                best_count = count
                best_type = case_type
        return best_type

    def score_significance(self, case: LegalCase) -> float:
        """Score case significance for journalism."""
        score = 0.3  # Base
        if case.case_type in (CaseType.CRIMINAL, CaseType.REGULATORY):
            score += 0.2
        if len(case.parties) > 2:
            score += 0.1
        if case.status in (CaseStatus.FILED, CaseStatus.HEARING_SCHEDULED):
            score += 0.1
        return min(1.0, score)


class TrendDetector:
    """Detect trends in legal filings."""

    def detect(self, cases: list[LegalCase]) -> list[LegalTrend]:
        """Detect trends from a list of cases."""
        trends = []

        # Group by case type
        type_counts: dict[CaseType, int] = {}
        for case in cases:
            type_counts[case.case_type] = type_counts.get(case.case_type, 0) + 1

        for case_type, count in type_counts.items():
            if count >= 3:
                trends.append(LegalTrend(
                    trend_type="filing_surge",
                    description=f"Increase in {case_type.value} filings: {count} cases",
                    case_count=count,
                    affected_entities=[],
                    significance=min(1.0, count / 10),
                    time_period="recent",
                ))

        # Detect entity clustering
        entity_counts: dict[str, int] = {}
        for case in cases:
            for party in case.parties:
                entity_counts[party] = entity_counts.get(party, 0) + 1

        for entity, count in entity_counts.items():
            if count >= 2:
                trends.append(LegalTrend(
                    trend_type="entity_clustering",
                    description=f"Entity '{entity}' appears in {count} cases",
                    case_count=count,
                    affected_entities=[entity],
                    significance=min(1.0, count / 5),
                    time_period="recent",
                ))

        return trends


class LegalRadarPipeline:
    """Full legal monitoring pipeline."""

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.court_client = CourtRecordsClient()
        self.classifier = CaseClassifier()
        self.trend_detector = TrendDetector()
        self.audit = AuditTrail("legal_radar")
        self.watched_entities: list[str] = []
        self.watched_cases: dict[str, LegalCase] = {}
        self.updates: list[CaseUpdate] = []

    async def search_cases(self, query: str,
                           court_type: str = None) -> list[LegalCase]:
        """Search for legal cases."""
        start_time = datetime.utcnow()
        result = await self.court_client.search_cases(query=query, court=court_type)

        cases = []
        if result.success:
            for item in result.data:
                case = LegalCase(
                    case_id=str(uuid.uuid4())[:8],
                    title=item.get("title", query),
                    case_type=self.classifier.classify(item.get("title", ""), item.get("summary", "")),
                    status=CaseStatus.PENDING,
                    court=item.get("court", "Unknown"),
                    parties=item.get("parties", []),
                    summary=item.get("summary", ""),
                    source_url=item.get("url", ""),
                )
                case.relevance_score = self.classifier.score_significance(case)
                cases.append(case)

        duration = (datetime.utcnow() - start_time).total_seconds() * 1000
        self.audit.log(
            operation="search_cases",
            category=AuditCategory.DATA_INGESTION,
            input_summary=f"Query: {query}",
            output_summary=f"Found {len(cases)} cases",
            duration_ms=duration,
        )

        return cases

    async def watch_entity(self, entity_name: str) -> bool:
        self.watched_entities.append(entity_name)
        return True

    async def watch_case(self, case: LegalCase) -> bool:
        self.watched_cases[case.case_id] = case
        return True

    async def check_updates(self) -> list[CaseUpdate]:
        """Check for updates on all watched cases and entities."""
        updates = []

        for case_id, case in self.watched_cases.items():
            result = await self.court_client.fetch_case(case_id)
            if result.success and result.data:
                update = CaseUpdate(
                    case_id=case_id,
                    update_type="status_change",
                    description=f"Update for case: {case.title}",
                    update_date=datetime.utcnow(),
                    source_url=case.source_url,
                )
                updates.append(update)

        self.updates.extend(updates)
        return updates

    async def generate_report(self) -> LegalMonitorReport:
        """Generate a monitoring report."""
        active_cases = list(self.watched_cases.values())
        trends = self.trend_detector.detect(active_cases)

        return LegalMonitorReport(
            watched_entities=self.watched_entities,
            watched_cases=list(self.watched_cases.keys()),
            active_cases=active_cases,
            recent_updates=self.updates[-50:],
            trends=trends,
        )
