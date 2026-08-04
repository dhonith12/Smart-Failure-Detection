# Software Requirements Specification (SRS)

## Smart Failure Detection — AI-Powered Risk & Failure Detection System for New Projects and Startups

| Field | Value |
| ----- | ----- |
| **Document Version** | 1.0 |
| **Date** | August 2026 |
| **Project Name** | Smart Failure Detection |
| **Project Code** | SFD-2026 |
| **Author** | Project Development Team |
| **Status** | Final |
| **Standards Reference** | IEEE Std 830-1998 (structure adapted) |

---

## Table of Contents

1. [Introduction](#1-introduction)
2. [Overall Description](#2-overall-description)
3. [External Interface Requirements](#3-external-interface-requirements)
4. [System Features / Functional Requirements](#4-system-features--functional-requirements)
5. [Non-Functional Requirements](#5-non-functional-requirements)
6. [Data Requirements (Database Schema)](#6-data-requirements-database-schema)
7. [ML Pipeline & Algorithm Specifications](#7-ml-pipeline--algorithm-specifications)
8. [Deployment & Operational Requirements](#8-deployment--operational-requirements)
9. [Appendix](#9-appendix)

---

# 1. Introduction

## 1.1 Purpose

This Software Requirements Specification (SRS) document defines the complete functional and non-functional requirements for the **Smart Failure Detection** system. The system is an AI-powered web application that helps founders, startups, and new project owners evaluate the viability of their business ideas before committing significant resources.

The system accepts basic project inputs (industry, business model, budget, target market, description) and automatically generates:

- **Market Analysis** (TAM / SAM / SOM sizing, growth rate, 5-year trend)
- **Competitor Landscape** (competitors with market share, funding, competitive position, strengths, weaknesses)
- **Risk Assessment** (overall risk score 0–100 + market/financial/competitive/operational sub-scores + risk level)
- **Actionable Recommendations** (prioritized, categorized action items)

This document is intended to be self-sufficient — it contains enough detail (inputs, outputs, algorithms, data model, interfaces, constraints) for a reader to understand the entire project without reading the source code.

## 1.2 Document Conventions

- Keywords **MUST**, **MUST NOT**, **REQUIRED**, **SHALL**, **SHALL NOT**, **SHOULD**, **SHOULD NOT**, **RECOMMENDED**, **MAY**, and **OPTIONAL** are interpreted as described in RFC 2119.
- Requirements are numbered uniquely: `FR-x.y` (functional), `NFR-x.y` (non-functional), `DATA-x.y` (data), `ML-x.y` (machine learning).
- Monetary values are stored as decimal numbers; currency is a per-project attribute (see `DATA-2`).
- All scores are normalized to a 0–100 scale unless explicitly stated otherwise.

## 1.3 Intended Audience and Reading Suggestions

| Audience | Relevance |
| -------- | --------- |
| Project stakeholders / reviewers | Read Sections 1, 2, 4 for scope and capabilities |
| Software developers | Read Sections 2, 4, 6, 7, 8 for implementation details |
| Testers / QA | Read Sections 4, 5, 6 for testable requirements |
| ML engineers | Read Section 7 for the ML pipeline specification |
| DevOps / deployment engineers | Read Section 8 for deployment requirements |
| End users | Read Sections 2.2 and 4 for the user-facing feature list |

## 1.4 Product Scope

The **Smart Failure Detection** system is a web-based decision-support tool that:

1. Lets a user record a new business project (name, industry, business model, currency, target market, budget, description).
2. Automatically produces a **market analysis**, **competitor landscape**, **risk assessment**, and **recommendation plan** for the project.
3. Uses a **three-tier prediction pipeline**: (a) live web data (Wikipedia + World Bank APIs) when network is available, (b) trained scikit-learn ML models when models exist, (c) a deterministic synthetic fallback generator when neither is available.
4. Persists all analyses in a relational database and exposes them through a modern, responsive web UI with charts and theme support.
5. Supports deployment to a free-tier cloud (Render) with PostgreSQL.

The system targets **startups and new projects** and is not a substitute for professional due-diligence; outputs are advisory.

## 1.5 References

| # | Reference |
| -- | --------- |
| [R1] | Project README (`README.md` in repository root) |
| [R2] | Django documentation — https://docs.djangoproject.com/en/5.2/ |
| [R3] | scikit-learn documentation — https://scikit-learn.org/ |
| [R4] | World Bank Open Data API — https://api.worldbank.org/ |
| [R5] | Wikipedia REST API v1 — https://en.wikipedia.org/api/rest_v1/ |
| [R6] | Chart.js documentation — https://www.chartjs.org/ |
| [R7] | Bootstrap 5 documentation — https://getbootstrap.com/docs/5.3/ |
| [R8] | Render Blueprint documentation — https://render.com/docs/blueprint-spec |

---

# 2. Overall Description

## 2.1 Product Perspective

The system is a new, self-contained product built as a Django web application. It does not integrate with an existing enterprise system. Its logical architecture is:

```
 ┌─────────────────────────────────────────────────────────────────────┐
 │                         Presentation Layer                          │
 │  Templates (Django) + Bootstrap 5 + Chart.js + custom CSS/JS         │
 │  Pages: Dashboard, Project Input, Risk Assessment, Recommendations   │
 └──────────────────────────────────┬──────────────────────────────────┘
                                    │ HTTP (GET / POST)
 ┌──────────────────────────────────▼──────────────────────────────────┐
 │                          Application Layer                          │
 │  Views (analyzer/views.py) — dashboard, project_input, risk,        │
 │  recommendations, delete + risk-scoring & recommendation engines    │
 │  Forms (analyzer/forms.py) — ProjectForm validation                  │
 └──────────────────────────────────┬──────────────────────────────────┘
                                    │ ORM / service calls
 ┌──────────────────────────────────▼──────────────────────────────────┐
 │                      Machine Learning Layer                          │
 │  predict.py  → predict_market_analysis(), predict_competitors()      │
 │  realtime.py → Wikipedia + World Bank live data                      │
 │  market_model.py / competitor_model.py → trained models             │
 │  data_generator.py → synthetic training data                         │
 └──────────────────────────────────┬──────────────────────────────────┘
                                    │ persistence
 ┌──────────────────────────────────▼──────────────────────────────────┐
 │                         Data Layer                                    │
 │  PostgreSQL (prod) / SQLite (local) — Project, MarketAnalysis,        │
 │  Competitor, RiskAssessment models                                    │
 └─────────────────────────────────────────────────────────────────────┘
```

### Prediction Pipeline Flow

```
User project input
        │
        ▼
fetch_realtime_market_data / fetch_realtime_competitors   (Wikipedia + World Bank APIs)
        │
        └── not available? ──► trained scikit-learn models (market_model, competitor_model)
                                     │
                                     └── no models? ──► deterministic fallback generator
        │
        ▼
Risk scoring engine ──► market / financial / competitive / operational risk ──► overall score + level
        │
        ▼
Recommendation engine ──► prioritized action plan
```

## 2.2 Product Functions (Summary)

| ID | Function | Description |
| -- | -------- | ----------- |
| F1 | Dashboard | Overview of all analyzed projects, total project count, total budget, active analyses, risk levels, quick actions (edit / risk / recommendations / delete) |
| F2 | Project Creation/Editing | Web form to create or update a project's basic details |
| F3 | Automatic Analysis Generation | On save/regenerate, produce market analysis + competitors + risk assessment automatically |
| F4 | Market Analysis Display | TAM/SAM/SOM cards, market-size bar chart, 5Y/3Y/1Y trend line chart |
| F5 | Competitor Landscape Display | Competitor cards with position badges, market share bars, funding, founded year, strengths/weaknesses |
| F6 | Risk Assessment Display | Overall score doughnut chart, risk radar chart, per-category score bars, competitor market-share horizontal bar chart |
| F7 | Recommendation Display | Summary stats, category pie chart, priority distribution bar chart, prioritized recommendation cards |
| F8 | Regenerate / Recalculate | Manually regenerate all ML predictions, or recalculate risk assessment |
| F9 | Project Deletion | Delete a project and all its dependent analysis records |
| F10 | Live Data Mode | Fetch real-time industry data from Wikipedia/World Bank when reachable |
| F11 | Multi-currency Support | INR, USD, EUR, GBP, JPY, AUD, CAD, SGD, AED with symbols and compact formatting |
| F12 | Dark/Light Theme | User-persisted theme toggle (localStorage) |
| F13 | Admin Panel | Django admin for CRUD on all entities |

## 2.3 User Classes and Characteristics

| Class | Description | Typical actions | Skill level |
| ----- | ----------- | --------------- | ----------- |
| End user (founder/analyst) | Evaluates business ideas; no account required | Create/edit projects, view analyses | Basic web literacy |
| Administrator | Manages data via Django admin, seeds demo data, trains models | `createsuperuser`, admin CRUD, `load_demo_data`, `train_ml` | Technical |
| Operations / DevOps | Deploys and monitors on Render | Git push → auto deploy | Technical |

**Authentication model:** The system currently exposes all core features without user authentication (no login wall). Admin-only capabilities are protected by Django's admin authentication.

## 2.4 Operating Environment

### Hardware

- Standard server hardware or free-tier cloud (Render free web service + free PostgreSQL, 512 MB RAM class).
- Client: any modern web browser (Chrome, Edge, Firefox, Safari) with JavaScript enabled.

### Software (Runtime — Development)

| Component | Version |
| --------- | ------- |
| Python | 3.11+ (runtime pinned to 3.11.8) |
| Django | 5.2.10 |
| Gunicorn | >=21.2, <24 |
| WhiteNoise | >=6.6, <7 |
| psycopg2-binary | 2.9.12 |
| dj-database-url | >=2.1 |
| requests | 2.32.5 |
| numpy | 2.4.2 |
| pandas | 3.0.1 |
| scikit-learn | 1.8.0 |
| joblib | 1.5.3 |
| PostgreSQL | 18 (production) / SQLite (optional local) |

### Frontend Libraries (loaded via CDN)

- Bootstrap 5.3.3 (CSS + JS bundle)
- Bootstrap Icons 1.11.3
- Chart.js 4.4.4

## 2.5 Design and Implementation Constraints

- **CON-1:** Must be built with Django 5.2 and Python 3.11.
- **CON-2:** Must run on the free tier of Render (deployment blueprint in `render.yaml`), which imposes a single web service process (`WEB_CONCURRENCY=1`) and a free PostgreSQL database.
- **CON-3:** Must work **offline**: when Wikipedia/World Bank APIs are unreachable, predictions MUST still be produced via trained models or fallback generator. No hard dependency on external APIs.
- **CON-4:** Models must be trained on **synthetically generated data** (no external dataset download at runtime); optional offline training via management command.
- **CON-5:** ML models are persisted as `joblib` files and committed alongside source so that predictions work without retraining.
- **CON-6:** The UI MUST support both dark and light themes and be responsive (mobile-first Bootstrap grid).
- **CON-7:** SECRET_KEY, DATABASE_URL, and DEBUG MUST be configurable via environment variables; production MUST run with `DEBUG=false`.
- **CON-8:** Static files MUST be served by WhiteNoise in production (no external static host).

## 2.6 User Documentation

- `README.md` — setup, usage, deployment, project structure, page reference.
- `Smart_Failure_Detection_Presentation.pptx` — project presentation deck.
- Screenshots folder — UI screenshots for each major page.
- This SRS document.

## 2.7 Assumptions and Dependencies

- **A-1:** Network access to Wikipedia and World Bank APIs is optional; absence degrades gracefully (live → model → fallback).
- **A-2:** Budget values are entered by the user in their chosen currency; no currency conversion is performed; total-budget dashboard metric sums raw numbers across currencies (documented limitation).
- **A-3:** All generated competitor entities are synthetic/predicted placeholders for analytical purposes, not real companies, unless live mode supplies industry context.
- **A-4:** The system does not require user registration to use core features.
- **A-5:** Free-tier database on Render expires after 30 days; upgrade is required for permanent data.
- **A-6:** Rendering of charts requires JavaScript (Chart.js).

---

# 3. External Interface Requirements

## 3.1 User Interfaces

### 3.1.1 Global Shell (`templates/base.html`)

- Responsive top navigation bar with: logo + product name, Dashboard link, Project Input link, and (when a current project exists in session) Risk Assessment and Recommendations links.
- Theme toggle button (moon/sun icon) — switches between `data-bs-theme="dark"` and `"light"`, persisted in `localStorage['theme']`, default **dark**.
- Auto-dismissible alert area for Django messages (success/info/warning/error), dismissed after 4 seconds.
- Footer with copyright text.
- All pages extend this base template.

### 3.1.2 Dashboard (`/`)

Requirements for the dashboard page:

- **UI-1:** Show page header with title and "New Project" button.
- **UI-2:** Show statistics cards: Total Projects, Total Budget (compact format, e.g., ₹X.XX Cr), Active Analyses.
- **UI-3:** Show table of all projects with columns: #, Project Name (+ creation date), Industry (badge), Business Model, Budget (currency-formatted), Risk Level (color-coded badge: low=green, medium=yellow, high=red, critical=dark), Actions.
- **UI-4:** Actions per project: Edit (opens project input with `?project_id=`), Risk Assessment, Recommendations, Delete (POST with confirmation dialog).
- **UI-5:** Empty state message with "Create Project" call-to-action when no projects exist.
- **UI-6:** Responsive: columns collapse to labeled stacked cards on small screens.

### 3.1.3 Project Input (`/project-input/`)

- **UI-7:** Step indicator showing current stage: (1) Project Info → (2) ML Predictions.
- **UI-8:** Project form fields (all required): Startup/Project Name, Industry Sector (dropdown of 20 industries), Business Model (dropdown of 17 models), Target Market (text), Budget (number) with currency selector, Project Description (textarea).
- **UI-9:** On submit, display a loading overlay with animated progress steps: Saving project → Fetching market data → Analyzing competitors → Finalizing predictions.
- **UI-10:** After save, display Section 2 "Market Analysis": four stat cards (TAM, SAM, SOM, Growth %), a bar chart for TAM/SAM/SOM, and a trend line chart with 5Y/3M/1Y duration toggles. Also a "Regenerate" button (with confirmation).
- **UI-11:** After save, display Section 3 "Competitors Landscape": cards per competitor with name, position badge (Leader/Challenger/Follower/Niche), market-share progress bar, funding, founded year, strength, weakness.
- **UI-12:** After save, display Section 4 quick-link cards to Risk Assessment and Recommendations pages.
- **UI-13:** If a project exists without market analysis, show a warning banner telling the user to click "Update Project" to generate predictions.
- **UI-14:** Chart formatting adapts to currency: INR uses ₹ Cr/L/K suffixes; other currencies use B/M/K suffixes.

### 3.1.4 Risk Assessment (`/project/<id>/risk/`)

- **UI-15:** Toolbar with Recalculate button (with spinner overlay), Recommendations link, Edit link.
- **UI-16:** Overall score doughnut chart (colored by level: <25 green, <50 yellow, <75 red, else deep red) with score text `X/100` and level label (LOW/MEDIUM/HIGH/CRITICAL).
- **UI-17:** Radar chart of Market/Financial/Competitive/Operational risk (0–100).
- **UI-18:** Per-category score rows with color-coded badges (danger >50, warning >25, success otherwise) and progress bars.
- **UI-19:** Horizontal bar chart of competitor market shares.
- **UI-20:** Loading overlay with steps: Analyzing market data → Evaluating financials → Assessing competition → Computing risk score.

### 3.1.5 Recommendations (`/project/<id>/recommendations/`)

- **UI-21:** Toolbar with "Risk Assessment" button (spinner overlay) and Edit link.
- **UI-22:** Summary stat cards: Risk Score, Recommendations count, High Priority count, Competitors count.
- **UI-23:** Charts: doughnut of recommendations by category; bar chart of priority distribution (High/Medium/Low).
- **UI-24:** Recommendation cards list, each showing category badge, priority badge (High=red, Medium=yellow, Low=green), sequence number, title, and truncated description.
- **UI-25:** Empty state with guidance and "Run Risk Assessment" / "Edit Project" actions.

## 3.2 Hardware Interfaces

None required beyond standard server/network hardware described in §2.4.

## 3.3 Software Interfaces

| Interface | Direction | Protocol | Purpose |
| --------- | --------- | -------- | ------- |
| Wikipedia REST API v1 (`https://en.wikipedia.org/api/rest_v1/page/summary/{term}`) | Outbound | HTTPS/JSON | Fetch industry summary for live market/competitor mode |
| World Bank API v2 (`https://api.worldbank.org/v2/country/all/indicator/NY.GDP.MKTP.KD.ZG?format=json&per_page=100`) | Outbound | HTTPS/JSON | Fetch global GDP growth to derive industry growth rate |
| Django admin | Inbound | HTTP | Admin CRUD |
| ORM (Django) | — | SQL | Persistence to PostgreSQL/SQLite |

## 3.4 Communication Interfaces

- All browser-to-server traffic over HTTP(S); production enforces HTTPS via `SECURE_SSL_REDIRECT`.
- CSRF protection enabled for all POST forms.
- External API calls use a timeout of 5 seconds and a custom `User-Agent: SmartFailureDetection/1.0`.

---

# 4. System Features / Functional Requirements

## 4.1 Project Management

### FR-1.1: Create Project
- **Description:** User submits a valid project form; system creates a `Project` record and runs the full prediction pipeline.
- **Inputs:** name, industry, business_model, currency, target_market, budget, description.
- **Process:** Validate via `ProjectForm` → save → set `request.session['current_project_id']` → run `_run_ml_predictions(project)`.
- **Outputs:** Project record + MarketAnalysis + Competitor records + RiskAssessment record; success message (live or dataset mode); redirect to `/project-input/?project_id=<id>`.
- **Validation:** All fields required (blank not allowed); budget numeric >= 0; industry and business_model from the defined choice lists.
- **Error handling:** If prediction fails, the project is still saved and a warning message "Project saved but prediction failed: <error>" is shown.

### FR-1.2: Edit Project
- **Description:** `?project_id=<id>` loads existing project into the form; POST updates it and re-runs predictions (deleting prior analysis records first).
- **Behavior:** Same pipeline as creation. The session's `current_project_id` is set to the edited project.

### FR-1.3: Delete Project
- **Description:** POST to `/project/<id>/delete/` deletes the project. Cascade deletes MarketAnalysis, Competitor, and RiskAssessment (via `on_delete=models.CASCADE`).
- **Outputs:** Deletes record, success message, redirect to dashboard.

### FR-1.4: Regenerate Predictions
- **Description:** GET `/project-input/?project_id=<id>&regenerate=1` deletes existing analysis and re-runs the pipeline.
- **Message:** Success "Predictions regenerated with live web data!" (live) or "Predictions regenerated using dataset (offline mode)." (model/fallback).

## 4.2 Market Analysis Generation

### FR-2.1: Compute TAM/SAM/SOM
- **Description:** System MUST produce Total Addressable Market (TAM), Serviceable Addressable Market (SAM), and Serviceable Obtainable Market (SOM) monetary estimates for the project.
- **Guarantees:** TAM >= SAM >= SOM enforced in model path (clamped); live/fallback generate SAM ∈ [5%,20%] of TAM and SOM ∈ [2%,15%] of SAM.
- **Output fields:** `tam`, `sam`, `som` (Decimal, 15,2), stored in `MarketAnalysis`.

### FR-2.2: Compute Growth Rate
- **Description:** Annual market growth rate (%) derived from live GDP data (live mode) or model/fallback.

### FR-2.3: Generate Market Trend
- **Description:** A JSON map of monthly values covering 5 years (60 monthly points keyed `YYYY-MM`) computed via compound monthly growth from a starting base, with small Gaussian noise (`σ=3%` in predict, `σ=5%` in training data).
- **Constraint:** Values MUST be >= 0.

## 4.3 Competitor Landscape Generation

### FR-3.1: Generate Competitor List
- **Description:** System MUST produce 1–12 competitors (typical live/fallback: 3–6) per project with fields: name, website, description, market_share (%), strength, weakness, position, funding, founded_year.
- **Positions:** leader, challenger, follower, niche.
- **Market share:** Total of generated competitors MUST be <= 100%; shares are rescaled proportionally if they exceed 100%.
- **Name pools:** Per-industry name pools of 12 names each (for 20 industries) defined in `predict.py`.

### FR-3.2: Competitor Ordering
- **Description:** Stored competitors MUST be ordered by market share descending (model Meta ordering `['-market_share']`).

## 4.4 Risk Assessment

### FR-4.1: Market Risk Score (0–100)
Computed by `_calc_market_risk`:
- **SOM/SAM ratio** (<0.01: +30; <0.05: +22; <0.10: +15; <0.20: +8); +25 if ratio uncomputable.
- **Growth rate** (<0: +25; <3: +18; <5: +12; >25: +3).
- **TAM** (<500k: +20; <1M: +15; <5M: +10; <10M: +5).
- **SAM/TAM ratio** (<0.05: +10; >0.5: +3).
- Cap at 100. If no MarketAnalysis → default 50.

### FR-4.2: Financial Risk Score (0–100)
Computed by `_calc_financial_risk`:
- **Budget** (<5k: +40; <10k: +30; <25k: +22; <50k: +15; <100k: +10; <500k: +5).
- **Budget vs average competitor funding ratio** (<0.05: +30; <0.10: +22; <0.25: +15; <0.5: +8; >2: +3).
- **Budget share of (budget + total competitor funding)** (<0.05: +10).
- +10 if no competitors. +10 extra if budget < 10k and industry in [ai_ml, healthtech, fintech, iot].
- Cap at 100.

### FR-4.3: Competitive Risk Score (0–100)
Computed by `_calc_competitive_risk`:
- Default 35 if no competitors.
- +12 per leader, +6 per challenger.
- **Total market share** (>85: +25; >70: +18; >50: +12; >30: +5).
- **Competitor count** (>5: +8; >3: +4).
- **Average funding** (>10M: +15; >5M: +10; >1M: +5).
- Cap at 100.

### FR-4.4: Operational Risk Score (0–100)
Computed by `_calc_operational_risk`:
- **Description length** (<50: +25; <100: +15; <200: +8).
- **Target market** (missing: +20; <20 chars: +10).
- **Industry risk** weights (blockchain 22, biotech 22, space_tech 20, healthtech 20, gaming 18, fintech/iot 16, cybersecurity/insurtech 14, ai_ml/cleantech 12, agritech/proptech/legaltech/other 10, martech/hrtech/edtech/ecommerce 8, saas 6).
- **Business model risk** weights (marketplace/two_sided/advertising/aggregator 12, d2c 10, b2c/freemium/on_demand/franchise/revenue_share 8, b2b2c 7, usage_based 6, b2b/api_saas/white_label 5, subscription 4).
- +10 if no competitors, +5 if exactly one.
- Cap at 100.

### FR-4.5: Overall Score and Level
- **Overall** = round((market + financial + competitive + operational) / 4, 2).
- **Level thresholds:** <25 → `low`; <50 → `medium`; <75 → `high`; else → `critical`.
- **Recalculate:** `?recalculate=1` on risk page recomputes and stores; message "Risk assessment recalculated!".

### FR-4.6: Auto-generation on Access
- If a project has no RiskAssessment when the risk page is accessed, the system MUST run the full prediction pipeline first and redirect back.

## 4.5 Recommendations

### FR-5.1: Generation Rules
Generated by `_generate_recommendations` with threshold rules:

| Category | Threshold | Priority | Title |
| -------- | --------- | -------- | ----- |
| Market | m_risk > 60 | High | Validate Market Demand Urgently |
| Market | m_risk > 40 | High | Refine Market Sizing Strategy |
| Market | m_risk > 25 | Medium | Focus on Niche Segments |
| Market | m_risk > 15 | Low | Monitor Market Growth Trends |
| Financial | f_risk > 60 | High | Secure Additional Funding Immediately |
| Financial | f_risk > 40 | High | Develop Conservative Financial Model |
| Financial | f_risk > 25 | Medium | Optimize Burn Rate |
| Financial | f_risk > 15 | Low | Explore Revenue Diversification |
| Competitive | c_risk > 60 | High | Develop Strong Differentiation Strategy |
| Competitive | c_risk > 40 | High | Build Competitive Moats |
| Competitive | c_risk > 25 | Medium | Monitor Competitor Moves |
| Competitive | c_risk > 15 | Low | Explore Strategic Partnerships |
| Operational | o_risk > 60 | High | Create Comprehensive Business Plan |
| Operational | o_risk > 40 | High | Strengthen Team and Processes |
| Operational | o_risk > 25 | Medium | Define Clear Milestones |
| Operational | o_risk > 15 | Low | Implement Quality Assurance |
| General | overall > 60 | High | Conduct Full Risk Mitigation Review |
| General | 40 < overall ≤ 60 | Medium | Establish Advisory Board |
| General | overall < 25 | Low | Strong Foundation — Focus on Execution |
| Technology | industry == ai_ml | Medium/Low | AI/ML Specific: Data Strategy |
| Compliance | industry == fintech | High | FinTech Specific: Regulatory Compliance |
| Compliance | industry == healthtech | High | HealthTech Specific: HIPAA Compliance |

- **FR-5.2:** If no recommendations match, a default "Complete Your Profile for Better Insights" (General/Medium) MUST be appended.
- **FR-5.3:** Recommendations MUST be stored as a JSON list on `RiskAssessment.recommendations`, each item `{category, priority, title, description}`.

### FR-5.4: High-Priority Count
- Recommendations page MUST compute and display the count of recommendations with `priority == 'High'`.

## 4.6 Dashboard

### FR-6.1: Aggregate Metrics
- `total_projects` = count of all projects.
- `total_budget` = sum of `budget` across all projects (raw sum across currencies — documented limitation, see A-2).
- `risk_count` = number of projects having a RiskAssessment.

### FR-6.2: Project Listing
- Projects listed newest-first (`-created_at`), with per-row risk badge and action buttons.

## 4.7 Live Data Mode

### FR-7.1: Live Market Data
- Fetch Wikipedia summary for the industry term mapped via `INDUSTRY_WIKI_TERMS` (20 industry→topic mappings, e.g., `ai_ml → Artificial_intelligence`).
- If a summary is returned, fetch World Bank GDP growth; derive growth rate = `abs(growth) * uniform(0.5, 1.5)`; fallback growth = `uniform(3, 15)`.
- Compute TAM/SAM/SOM from budget (multiplier 500 if budget > 100k else 300).
- Return dict tagged `source='live'`.

### FR-7.2: Live Competitor Data
- If Wikipedia summary available, generate 3–6 competitors tagged `source='live'`.

### FR-7.3: Graceful Degradation
- If live fetch raises exception or returns no data, MUST return `None` so the caller falls through to models/fallback. No user-visible error.

## 4.8 Multi-Currency Support

### FR-8.1: Supported Currencies
- INR, USD, EUR, GBP, JPY, AUD, CAD, SGD, AED (3-letter codes).

### FR-8.2: Formatting
- Template filter `currency_format` produces INR compact format (₹ Cr/L/K) or standard format ($ B/M/K) per currency.
- Filter `human_format` produces suffixless compact numbers for the total-budget metric.
- Chart.js formatting uses the same compact logic client-side.

---

# 5. Non-Functional Requirements

## 5.1 Performance

- **NFR-1.1:** A prediction run (live fetch or model inference) MUST complete within a few seconds; external API calls time out after 5 seconds each.
- **NFR-1.2:** Dashboard with all projects MUST render without pagination delays for expected scale (small data sets, free-tier usage). `related_name` reverse lookups are used to avoid N+1 where practical.
- **NFR-1.3:** Model inference on a single project (4 market models + 4 competitor models) MUST be near-instant (<1 s on free tier).

## 5.2 Availability & Reliability

- **NFR-2.1:** The system MUST remain functional without internet access by falling back to models/synthetic data (offline-first).
- **NFR-2.2:** Free-tier Render: the app sleeps after ~15 min of inactivity; first request after sleep may take 30–60 s to wake. Documented behavior, not a defect.
- **NFR-2.3:** Migration failures, missing models, or unavailable DB MUST produce user-facing error messages, not silent data corruption.

## 5.3 Security

- **NFR-3.1:** CSRF protection MUST be enabled on all POST endpoints (delete form, project form).
- **NFR-3.2:** Production MUST use `DEBUG=false`, secure session cookies, secure CSRF cookies, and HTTPS redirect (`SECURE_SSL_REDIRECT`).
- **NFR-3.3:** `SECRET_KEY` MUST be sourced from environment; never committed in production values (dev fallback exists).
- **NFR-3.4:** `ALLOWED_HOSTS` MUST be configurable; Render external hostname automatically appended; `CSRF_TRUSTED_ORIGINS` configured for `*.onrender.com` in production.
- **NFR-3.5:** External API calls MUST set an identifying User-Agent header.
- **NFR-3.6:** No secrets, API keys, or database credentials MAY be committed to the repository.

## 5.4 Usability

- **NFR-4.1:** UI MUST be responsive (Bootstrap 5 grid) on desktop, tablet, and mobile.
- **NFR-4.2:** All destructive/compute-heavy actions (delete, regenerate, recalculate) MUST confirm or show progress indicators.
- **NFR-4.3:** Loading overlays with animated step lists MUST be shown during long operations to communicate progress.
- **NFR-4.4:** Theme preference MUST persist across sessions (localStorage), default dark.

## 5.5 Maintainability

- **NFR-5.1:** Code MUST follow Django project conventions (app under `analyzer/`, project config under `smart_failure/`).
- **NFR-5.2:** ML modules MUST be isolated under `analyzer/ml/` with clear separation: prediction orchestration, live data, model training, data generation.
- **NFR-5.3:** Management commands MUST encapsulate data seeding (`load_demo_data`) and model training (`train_ml`).
- **NFR-5.4:** Risk scoring logic MUST be implemented in a single module (`views.py` helper functions) and duplicated consistently in the demo-data command to keep behavior aligned.
- **NFR-5.5:** Models are versioned via Django migrations (`0001_initial`, `0002_...`).

## 5.6 Portability & Deployability

- **NFR-6.1:** MUST run locally on Windows/macOS/Linux with PostgreSQL or SQLite.
- **NFR-6.2:** MUST deploy to Render via blueprint (`render.yaml`) with automatic deploys on push to `main`.
- **NFR-6.3:** `runtime.txt` MUST pin Python 3.11.8; `build.sh` MUST install dependencies and run `collectstatic`.

## 5.7 Scalability & Capacity

- **NFR-7.1:** Designed for small-to-medium usage (free tier). DB stores up to thousands of projects comfortably.
- **NFR-7.2:** Trend data stored as JSON (60 monthly points per project) — acceptable at target scale.

## 5.8 Testability

- **NFR-8.1:** All risk-score thresholds, level boundaries, and recommendation rules in §4.4/§4.5 MUST be unit-testable against fixed inputs.
- **NFR-8.2:** Django's test framework (`analyzer/tests.py`) is available; tests may be added without framework changes.

---

# 6. Data Requirements (Database Schema)

## 6.1 Entity–Relationship Overview

```
 Project 1 ──── 1 MarketAnalysis
 Project 1 ──── N Competitor
 Project 1 ──── 1 RiskAssessment
```

- `MarketAnalysis` and `RiskAssessment` are OneToOne to Project.
- `Competitor` is Many-to-One to Project (related_name `competitors`).

## DATA-1: Project

| Field | Type | Constraints | Notes |
| ----- | ---- | ----------- | ----- |
| id | AutoField (BigAutoField) | PK | |
| name | CharField(200) | required | |
| industry | CharField(50) | required; choices=20 industries | See choices list below |
| business_model | CharField(50) | required; choices=17 models | |
| currency | CharField(3) | default 'INR'; choices=9 currencies | |
| target_market | CharField(300) | required | |
| budget | DecimalField(15,2) | required | |
| description | TextField | required | |
| created_at | DateTimeField | auto_now_add | |
| updated_at | DateTimeField | auto_now | |

**Industry choices:** ai_ml (AI & Machine Learning), fintech, healthtech, biotech, edtech, cybersecurity, space_tech, agritech, insurtech, proptech, legaltech, martech, hrtech, cleantech (CleanTech / Climate Tech), ecommerce, saas, iot, blockchain (Blockchain / Web3), gaming, other.

**Business model choices:** b2b, b2c, b2b2c, d2c, marketplace, two_sided, subscription, freemium, usage_based, api_saas, advertising, revenue_share, white_label, franchise, aggregator, on_demand, other.

**Currency choices:** INR, USD, EUR, GBP, JPY, AUD, CAD, SGD, AED.

## DATA-2: MarketAnalysis

| Field | Type | Constraints | Notes |
| ----- | ---- | ----------- | ----- |
| id | AutoField | PK | |
| project | OneToOneField(Project) | FK, CASCADE, related_name='marketanalysis' | |
| tam | DecimalField(15,2) | required | Total Addressable Market |
| sam | DecimalField(15,2) | required | Serviceable Addressable Market |
| som | DecimalField(15,2) | required | Serviceable Obtainable Market |
| trend_data | JSONField | default {} | `{"YYYY-MM": value}` 60 points |
| growth_rate | DecimalField(5,2) | default 0 | annual % |
| created_at | DateTimeField | auto_now_add | |

## DATA-3: Competitor

| Field | Type | Constraints | Notes |
| ----- | ---- | ----------- | ----- |
| id | AutoField | PK | |
| project | ForeignKey(Project) | CASCADE, related_name='competitors' | |
| name | CharField(200) | required | |
| website | URLField | blank/null | |
| description | TextField | blank | |
| market_share | DecimalField(5,2) | default 0 | % |
| strength | TextField | blank | |
| weakness | TextField | blank | |
| position | CharField(50) | choices leader/challenger/follower/niche; default follower | |
| funding | DecimalField(15,2) | default 0 | |
| founded_year | IntegerField | default 2020 | |
| Meta ordering | — | -market_share | |

## DATA-4: RiskAssessment

| Field | Type | Constraints | Notes |
| ----- | ---- | ----------- | ----- |
| id | AutoField | PK | |
| project | OneToOneField(Project) | CASCADE, related_name='riskassessment' | |
| overall_score | DecimalField(5,2) | default 0 | 0–100 |
| market_risk | DecimalField(5,2) | default 0 | |
| financial_risk | DecimalField(5,2) | default 0 | |
| competitive_risk | DecimalField(5,2) | default 0 | |
| operational_risk | DecimalField(5,2) | default 0 | |
| risk_level | CharField(20) | choices low/medium/high/critical; default medium | |
| recommendations | JSONField | default list | `[{category, priority, title, description}]` |
| created_at | DateTimeField | auto_now_add | |

## DATA-5: Data Integrity Rules

- Deleting a Project MUST cascade-delete all related MarketAnalysis, Competitor, RiskAssessment rows.
- MarketAnalysis.trend_data values MUST be non-negative.
- Competitor.market_share sums across a project SHOULD be <= 100%.
- Budgets and monetary analysis values are stored in the project's chosen currency; no conversion is performed.

## DATA-6: Admin Interface

- Registered admin models: Project, MarketAnalysis, Competitor, RiskAssessment.
- Project admin: list columns name/industry/business_model/budget/created_at; filters industry, business_model; search name/description.
- MarketAnalysis admin: columns project/tam/sam/som/growth_rate; search project name.
- Competitor admin: columns name/project/position/market_share/funding; filters position, project; search name.
- RiskAssessment admin: columns project/overall_score/risk_level + four sub-scores; filter risk_level; search project name.

---

# 7. ML Pipeline & Algorithm Specifications

## 7.1 Feature Extraction

For a given `Project`, features are:

| Feature | Source |
| ------- | ------ |
| industry | project.industry (categorical) |
| business_model | project.business_model (categorical) |
| budget | float(project.budget) (numeric) |
| target_market_length | len(target_market) (numeric) |
| description_length | len(description) (numeric) |

## 7.2 Preprocessing

- Categorical features → OneHotEncoder (`handle_unknown='ignore'`, sparse output False).
- Numeric features → StandardScaler.
- Combined via ColumnTransformer into a Pipeline.

## 7.3 Market Models (`market_model.py`)

Four GradientBoostingRegressor models, one per target:

| Target | Model Hyperparameters |
| ------ | --------------------- |
| tam | GBR n_estimators=200, max_depth=6, lr=0.1, min_samples_split=10, min_samples_leaf=5, random_state=42 |
| sam | same |
| som | same |
| growth_rate | same |

- Train/test split 80/20, random_state=42.
- Metrics reported: R² and MAE per target.
- Saved as `market_{name}.joblib` under `analyzer/ml/models/`.

**Inference constraints:** `tam >= 1,000,000`, `sam >= 100,000`, `som >= 10,000` (floor via max()); if `sam > tam` → `sam = tam*0.15`; if `som > sam` → `som = sam*0.10`.

## 7.4 Competitor Models (`competitor_model.py`)

Four GradientBoostingRegressor models:

| Target | Hyperparameters |
| ------ | --------------- |
| n_competitors | GBR n_estimators=150, max_depth=5, lr=0.1, min_samples_split=10, min_samples_leaf=5, rs=42 |
| avg_competitor_funding | same |
| leader_count | same |
| challenger_count | same |

Saved as `competitor_{name}.joblib`.

**Inference constraints:** `n_competitors ∈ [1,12]`; `avg_funding >= 100,000`; `leaders ≤ n`; `challengers ≤ n − leaders`.

## 7.5 Synthetic Data Generation (`data_generator.py`)

- Generates `n_samples` records (default 2000, seed 42).
- Per-industry config table (20 industries) defines ranges for: TAM, SAM ratio, SOM ratio, growth rate, competitor count, average funding, leader probability, budget range.
- Market shares sampled from a Dirichlet distribution (`alpha=2`) then sorted descending.
- Trend data: 60 monthly points, base = sam*0.8, monthly growth compounding, noise `σ=5%`.
- Output flattened to CSV `training_data.csv` (14 columns) and an in-memory rich dataset.

## 7.6 Training Command (`train_ml`)

- Usage: `python manage.py train_ml --samples 2000 [--force]`.
- Behavior: refuses to retrain if models already exist unless `--force`.
- Steps: generate dataset → save CSV → train market models → save → train competitor models → save → print metrics.

## 7.7 Model Loading & Availability

- `load_market_models()` / `load_competitor_models()` return dicts of models found on disk; missing files are skipped.
- `predict.py` treats an empty dict as "no models" and falls back to the deterministic generator (`_fallback_market_analysis`, `_fallback_competitors`).

## 7.8 Deterministic Fallback Generator

- **Market:** `tam = budget × industry_multiplier × uniform(0.8,1.5)`; industry multipliers range 120 (blockchain) to 800 (fintech/space_tech); `sam = tam × uniform(0.05,0.20)`; `som = sam × uniform(0.02,0.15)`; growth `uniform(5,25)`.
- **Competitors:** 3–6 competitors built from per-industry name pool with positions and share/funding sampling rules; strengths/weaknesses drawn from 10-element template lists.

## 7.9 Pipeline Orchestration (`predict.py`)

`predict_market_analysis(project)`:
1. Try `fetch_realtime_market_data` → if truthy return (live).
2. Load market models → if present, predict and return (dataset).
3. Else return fallback.

`predict_competitors(project)`:
1. Try `fetch_realtime_competitors` → if truthy return (live).
2. Load competitor models → predict counts/funding → build list and return (dataset).
3. Else return fallback.

The `source` key (when `'live'`) is popped by the caller before persisting; views report whether predictions used live data.

## 7.10 Accuracy & Quality Notes

- Models are trained purely on synthetic data; the primary goal is consistent, plausible predictions, not real-world accuracy.
- Fallback and model outputs are interchangeable in the risk engine because risk scoring consumes only the persisted analysis fields.

---

# 8. Deployment & Operational Requirements

## 8.1 Local Development

1. `python -m venv venv` + activate.
2. `pip install -r requirements.txt`.
3. Set `DATABASE_URL` (default `postgresql://postgres:root@localhost:5432/smart_failure_db`; or `sqlite:///db.sqlite3`).
4. `python manage.py migrate`.
5. `python manage.py runserver` → http://127.0.0.1:8000.

## 8.2 Optional Data & Models

- `python manage.py load_demo_data [--clear]` → 7 demo projects spanning low/medium/high risk, with full analyses.
- `python manage.py train_ml --samples 2000 [--force]` → trains and saves models.
- `python manage.py createsuperuser` → admin account.

## 8.3 Production (Render)

- `render.yaml` blueprint provisions: free PostgreSQL database `smart_failure_db` and a free web service.
- Env vars wired automatically: `DATABASE_URL`, `SECRET_KEY` (generated), `DEBUG=false`, `ALLOWED_HOSTS=*`, `PYTHON_VERSION=3.11.8`, `WEB_CONCURRENCY=1`.
- Build: `./build.sh` (pip install + `collectstatic --noinput`).
- Start: `sh -c "python manage.py migrate --noinput && gunicorn smart_failure.wsgi:application --bind 0.0.0.0:${PORT:-8000}"`.
- Health check path `/`.
- **Auto-deploy:** every push to `main` triggers redeployment.
- **Limitations:** app sleeps after ~15 min idle; free DB expires after 30 days.

## 8.4 URL Routing

| URL Pattern | View | Name |
| ----------- | ---- | ---- |
| `/` | dashboard | `dashboard` |
| `/dashboard/` | redirect → dashboard | — |
| `/project-input/` | project_input | `project_input` |
| `/project/<int:project_id>/risk/` | risk_assessment | `risk_assessment` |
| `/project/<int:project_id>/recommendations/` | recommendations | `recommendations` |
| `/project/<int:project_id>/delete/` | project_delete | `project_delete` |
| `/admin/` | Django admin | — |

## 8.5 Query Parameters / Triggers

- `?project_id=<id>` on project-input → load project for edit.
- `?project_id=<id>&regenerate=1` → regenerate all predictions.
- `?recalculate=1` on risk page → recompute risk assessment.

---

# 9. Appendix

## 9.1 Glossary

| Term | Definition |
| ---- | ---------- |
| TAM | Total Addressable Market — total revenue opportunity for a product/service in a given market |
| SAM | Serviceable Addressable Market — portion of TAM reachable given business model/geography |
| SOM | Serviceable Obtainable Market — portion of SAM realistically capturable short-term |
| Live mode | Predictions computed using Wikipedia/World Bank web data |
| Dataset mode | Predictions computed using trained scikit-learn models |
| Fallback | Deterministic synthetic generator used when models are absent |
| Risk level | Categorical label derived from overall score: low/medium/high/critical |

## 9.2 Abbreviations

| Abbreviation | Meaning |
| ------------ | ------- |
| SRS | Software Requirements Specification |
| ML | Machine Learning |
| ORM | Object-Relational Mapping |
| CSRF | Cross-Site Request Forgery |
| GBR | GradientBoostingRegressor |
| CI/CD | Continuous Integration / Continuous Deployment |
| API | Application Programming Interface |
| SaaS | Software as a Service |
| KPI | Key Performance Indicator |
| HIPAA | Health Insurance Portability and Accountability Act |
| PCI DSS | Payment Card Industry Data Security Standard |
| AML/KYC | Anti-Money Laundering / Know Your Customer |

## 9.3 Known Limitations (Explicit)

1. Dashboard "Total Budget" sums budgets across mixed currencies without FX conversion.
2. Competitor entities are synthetic predictions, not verified real companies.
3. ML models trained on synthetic data — output should be treated as advisory, not fact.
4. No user registration/roles on core features; everything is globally accessible.
5. Free-tier production sleeps after inactivity and free database has 30-day expiry.
6. Trend chart data is generated (monthly compounding + noise), not sourced from real market reports.
7. No automated test coverage is currently committed (`analyzer/tests.py` is a stub).

## 9.4 Acceptance Criteria Checklist

- [ ] User can create a project via the form and view generated market analysis and competitors.
- [ ] User can view risk assessment with overall + 4 sub-scores and correct level labels.
- [ ] User can view recommendations grouped with priority badges.
- [ ] Regenerate and Recalculate actions update persisted data and show progress UI.
- [ ] Delete removes a project and all dependent records.
- [ ] App runs locally with SQLite and in production on Render with PostgreSQL.
- [ ] Dark/light theme persists; all pages render on mobile and desktop.
- [ ] System works offline (no live API) via models/fallback without errors.
- [ ] `python manage.py migrate`, `load_demo_data`, and `train_ml` execute successfully.
- [ ] Risk scores, levels, and recommendation thresholds match §4.4/§4.5 exactly for known inputs.
