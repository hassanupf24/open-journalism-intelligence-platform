"""
Data Ingestion Module

Provides connectors to open data sources for journalism research.
"""

from core.ingestion.base import BaseIngestionClient
from core.ingestion.crossref import CrossrefClient
from core.ingestion.openalex import OpenAlexClient
from core.ingestion.court_records import CourtRecordsClient
from core.ingestion.web_scraper import WebScraper

__all__ = [
    "BaseIngestionClient",
    "CrossrefClient",
    "OpenAlexClient",
    "CourtRecordsClient",
    "WebScraper",
]
