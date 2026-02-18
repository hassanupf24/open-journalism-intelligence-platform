# OJIP Agents

This document provides an overview of all 15 agents in the OpenJournalism Intelligence Platform.

## Agent Summary

| Agent | Purpose | Key Features |
|-------|---------|--------------|
| Source Scout | Find expert sources | Credibility scoring, academic database search |
| FOIA Assistant | Manage records requests | Template generation, lifecycle tracking |
| Fact-Check Sentinel | Verify claims | Evidence linking, confidence calibration |
| Beat Monitor | Track regulatory changes | Rule-based alerting, RSS monitoring |
| Interview Intelligence | Prepare for interviews | Question generation, contradiction detection |
| Document Whisperer | Process documents | OCR, metadata stripping, entity extraction |
| Misinformation Tracker | Track false narratives | Claim fingerprinting, spread analysis |
| Local News Gap Finder | Find underreported areas | Census data, coverage analysis |
| Story Angle Generator | Suggest fresh angles | Trend analysis, uniqueness scoring |
| Ethics & Bias Auditor | Check for bias | Source diversity, loaded language detection |
| Money Trail | Follow financial connections | Corporate registry search, ownership chains |
| Legal Radar | Monitor court filings | Docket tracking, case alerts |
| Whistleblower Intake | Secure submissions | Encryption, metadata stripping |
| Context Memory | Cross-story context | Semantic search, entity tracking |
| Impact Tracker | Measure story impact | Citation tracking, policy response monitoring |

## Detailed Descriptions

### 1. Source Scout
**Purpose**: Proactively discover, vet, and rank credible human sources.

Uses open academic databases (Crossref, OpenAlex) to find experts on specific topics. Provides fully decomposable credibility scores with evidence links.

### 2. FOIA Assistant
**Purpose**: Manage FOIA requests end-to-end.

Features template-driven drafting, deterministic state machine for lifecycle tracking, and automated deadline management.

### 3. Fact-Check Sentinel
**Purpose**: Verify claims with transparent evidence linking.

Extracts atomic claims from text, retrieves evidence from authoritative sources, and provides calibrated confidence scores.

### 4. Beat Monitor
**Purpose**: Rule-based alerting on government feeds.

Monitors RSS feeds, regulatory filings, and government announcements with customizable alert rules.

### 5. Interview Intelligence
**Purpose**: Generate informed interview questions.

Aggregates research on interview subjects and generates topic-based questions with follow-up suggestions.

### 6. Document Whisperer
**Purpose**: OCR and summarize leaked documents.

Uses open-source OCR (Tesseract), extracts entities, and strips metadata for source protection.

### 7. Misinformation Tracker
**Purpose**: Track the spread of false narratives.

Fingerprints claims, clusters similar variants, and analyzes spread patterns.

### 8. Local News Gap Finder
**Purpose**: Identify underreported areas.

Uses census and public data to find communities lacking news coverage.

### 9. Story Angle Generator
**Purpose**: Suggest fresh story angles.

Analyzes coverage gaps and data trends to generate unique story ideas.

### 10. Ethics & Bias Auditor
**Purpose**: Check drafts for bias and ethical issues.

Analyzes source diversity, detects loaded language, and provides improvement suggestions.

### 11. Money Trail
**Purpose**: Follow financial connections.

Searches corporate registries and SEC filings to build ownership chains.

### 12. Legal Radar
**Purpose**: Monitor court dockets.

Uses CourtListener API to track cases and set entity-based alerts.

### 13. Whistleblower Intake
**Purpose**: Secure intake for sensitive tips.

Provides end-to-end encryption and complete metadata stripping.

### 14. Context Memory
**Purpose**: Cross-story context and memory.

Stores and retrieves context across stories using semantic search.

### 15. Impact Tracker
**Purpose**: Measure story impact.

Tracks citations, social media reach, and policy responses.
