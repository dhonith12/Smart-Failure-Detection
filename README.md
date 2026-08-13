<div align="center">

# Smart Failure Detection

### AI-Powered Risk & Failure Detection System for New Projects and Startups

[![Live Demo](https://img.shields.io/badge/LIVE%20DEMO-Open%20App-46E3B7?style=for-the-badge&logo=render&logoColor=white)](https://smart-failure-detection-x7mf.onrender.com)
[![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Django 5.2](https://img.shields.io/badge/Django-5.2-092E20?logo=django)](https://www.djangoproject.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-18-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![scikit-learn](https://img.shields.io/badge/ML-scikit--learn-F7931E?logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![License](https://img.shields.io/badge/License-Apache%202.0-blue)](LICENSE)

**Live site:** [https://smart-failure-detection-x7mf.onrender.com](https://smart-failure-detection-x7mf.onrender.com)

**GitHub:** [https://github.com/dhonith12/Smart-Failure-Detection](https://github.com/dhonith12/Smart-Failure-Detection)

---

**Submitted to:** Mr. Badhusha S, Instructor
**Course:** Infosys Springboard
**Developer:** Tirumalasetti Veera Naga Sai Dhoni

---

</div>

## Table of Contents

| # | Section | Description |
|---|---------|-------------|
| 1 | [Abstract](#abstract) | Project summary and objectives |
| 2 | [Introduction](#introduction) | Background, motivation, and problem statement |
| 3 | [System Architecture](#system-architecture) | Layered architecture and prediction pipeline |
| 4 | [Key Features](#key-features) | Complete feature list |
| 5 | [Tech Stack](#tech-stack) | Technologies used across all layers |
| 6 | [Database Schema](#database-schema) | Entity-relationship model and field specifications |
| 7 | [ML Pipeline](#ml-pipeline) | Feature extraction, model training, and prediction flow |
| 8 | [Risk Scoring Algorithm](#risk-scoring-algorithm) | Market, financial, competitive, and operational risk computation |
| 9 | [Recommendation Engine](#recommendation-engine) | Rule-based prioritized action plan generation |
| 10 | [Project Showcase](#project-showcase) | Screenshots of all major pages |
| 11 | [Getting Started](#getting-started) | Prerequisites, installation, and local setup |
| 12 | [Deployment on Render](#deployment-on-render) | GitHub + Render CI/CD pipeline |
| 13 | [Project Structure](#project-structure) | Directory layout and file descriptions |
| 14 | [URL Routes](#url-routes) | All endpoint patterns |
| 15 | [Developer Information](#developer-information) | Credits and contact |

---

## Abstract

Smart Failure Detection is an AI-powered web application designed to help founders, startups, and project owners evaluate the viability of their business ideas before committing significant resources. The system accepts basic project inputs -- industry, business model, budget, target market, and project description -- and automatically generates comprehensive **market analysis** (TAM/SAM/SOM sizing), **competitor landscape** (market share, funding, strengths, weaknesses), **risk assessment** (overall score 0-100 with market, financial, competitive, and operational sub-scores), and **actionable recommendations** (prioritized, categorized action items).

Built with Django 5.2, scikit-learn, and PostgreSQL, the system uses a **three-tier prediction pipeline**: live web data from Wikipedia and World Bank APIs, trained ML models (GradientBoosting Regressors), and a deterministic fallback generator. The application features a modern responsive UI with dark/light theme support, multi-currency handling (INR, USD, EUR, GBP, JPY, AUD, CAD, SGD, AED), and is deployed on Render with automatic CI/CD on every push to GitHub.

The project was developed as part of the **Infosys Springboard** program and demonstrates the integration of machine learning with web development to solve real-world business decision-making challenges.

---

## Introduction

### Background

Starting a new business or project is inherently risky. Founders often invest significant time and capital without a data-driven understanding of market size, competitive landscape, or financial viability. Traditional market research is expensive and time-consuming, making it inaccessible to early-stage startups.

### Problem Statement

There is a need for an automated, intelligent system that can rapidly assess the viability of a business idea by analyzing market conditions, identifying competitors, quantifying risks, and providing actionable recommendations -- all from basic project inputs.

### Solution

Smart Failure Detection addresses this problem by combining machine learning models with real-time web data to generate comprehensive business intelligence reports. The system:

1. Accepts minimal project inputs (industry, business model, budget, target market, description)
2. Automatically generates market sizing (TAM/SAM/SOM), competitor analysis, and growth trends
3. Computes multi-dimensional risk scores using a rule-based engine
4. Produces prioritized, categorized recommendations tailored to the project's industry and risk profile
5. Works both online (live API data) and offline (trained models + fallback generator)

### Objectives

- Build a Django-based web application with a modern, responsive UI
- Implement a machine learning pipeline for market and competitor prediction
- Integrate real-time data from Wikipedia and World Bank APIs
- Design a rule-based risk scoring engine with four dimensions
- Generate actionable, prioritized recommendations
- Deploy on a free-tier cloud platform (Render) with CI/CD via GitHub
- Support multiple currencies and dark/light themes

---

## System Architecture

The application follows a four-layer architecture:

```
┌─────────────────────────────────────────────────────────────────────┐
│                        Presentation Layer                            │
│   Django Templates + Bootstrap 5 + Chart.js + Custom CSS/JS         │
│   Pages: Dashboard, Project Input, Risk Assessment, Recommendations │
└──────────────────────────────────┬──────────────────────────────────┘
                                   │ HTTP (GET / POST)
┌──────────────────────────────────▼──────────────────────────────────┐
│                         Application Layer                            │
│   Views (analyzer/views.py) -- dashboard, project_input, risk,      │
│   recommendations, delete + risk-scoring & recommendation engines   │
│   Forms (analyzer/forms.py) -- ProjectForm validation                │
└──────────────────────────────────┬──────────────────────────────────┘
                                   │ ORM / Service Calls
┌──────────────────────────────────▼──────────────────────────────────┐
│                      Machine Learning Layer                          │
│   predict.py   -> predict_market_analysis(), predict_competitors()  │
│   realtime.py  -> Wikipedia + World Bank live data                   │
│   market_model.py / competitor_model.py -> trained models           │
│   data_generator.py -> synthetic training data                       │
└──────────────────────────────────┬──────────────────────────────────┘
                                   │ Persistence
┌──────────────────────────────────▼──────────────────────────────────┐
│                          Data Layer                                  │
│   PostgreSQL (prod) / SQLite (local)                                 │
│   Models: Project, MarketAnalysis, Competitor, RiskAssessment        │
└─────────────────────────────────────────────────────────────────────┘
```

### Prediction Pipeline Flow

```
User project input
        |
        v
fetch_realtime_market_data / fetch_realtime_competitors
        |                    (Wikipedia + World Bank APIs)
        |
        +-- not available? --> trained scikit-learn models
        |                       (market_model, competitor_model)
        |                           |
        |                           +-- no models? --> deterministic fallback
        |
        v
Risk scoring engine --> market / financial / competitive / operational
        |                   --> overall score + level
        v
Recommendation engine --> prioritized action plan
```

The three-tier pipeline ensures the system always produces results:
- **Tier 1 (Live):** Fetches real-time data from Wikipedia REST API and World Bank API
- **Tier 2 (ML Models):** Uses trained GradientBoosting Regressors saved as joblib files
- **Tier 3 (Fallback):** Deterministic synthetic generator with industry-specific multipliers

---

## Key Features

| Feature | Description |
|---------|-------------|
| **Project Dashboard** | Overview of all projects with total budget, risk counts, and quick actions |
| **Market Analysis** | TAM / SAM / SOM sizing, annual growth rate, and a 5-year trend chart |
| **Competitor Analysis** | Generated competitor landscape with market share, funding, position, strengths, weaknesses |
| **Risk Assessment** | Overall risk score (0-100) plus market, financial, competitive, and operational sub-scores |
| **Recommendations** | Prioritized, categorized action items tailored to industry and risk profile |
| **Live Data Mode** | Fetches real-time data from Wikipedia and World Bank APIs with automatic fallback |
| **Multi-Currency Support** | INR, USD, EUR, GBP, JPY, AUD, CAD, SGD, AED with compact formatting |
| **Dark / Light Theme** | Modern Bootstrap 5 + Chart.js UI with persistent theme toggle |
| **Responsive Design** | Works on desktop, tablet, and mobile devices |
| **Auto-Deploy** | CI/CD via GitHub -- every push to main redeploys on Render automatically |

---

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Python 3.11, Django 5.2 |
| Database | PostgreSQL 18 (production), SQLite (local development) |
| ML / Data Science | scikit-learn 1.8, pandas 3.0, numpy 2.4, joblib 1.5 |
| External APIs | Wikipedia REST API v1, World Bank API v2 (via `requests`) |
| Frontend | HTML5, CSS3, JavaScript, Bootstrap 5.3, Bootstrap Icons 1.11, Chart.js 4.4 |
| Production Server | Gunicorn 21+ |
| Static Files | WhiteNoise 6.6+ |
| Hosting | Render (free tier) |
| Version Control | Git + GitHub |
| Deployment Config | Render Blueprint (`render.yaml`) |

---

## Database Schema

### Entity-Relationship Diagram

```
Project 1 ──── 1 MarketAnalysis
Project 1 ──── N Competitor
Project 1 ──── 1 RiskAssessment
```

### Project

| Field | Type | Description |
|-------|------|-------------|
| id | BigAutoField | Primary key |
| name | CharField(200) | Project name |
| industry | CharField(50) | Industry sector (20 choices) |
| business_model | CharField(50) | Business model (17 choices) |
| currency | CharField(3) | Currency code (9 choices, default INR) |
| target_market | CharField(300) | Target market description |
| budget | DecimalField(15,2) | Project budget |
| description | TextField | Detailed project description |
| created_at | DateTimeField | Auto-set on creation |
| updated_at | DateTimeField | Auto-set on update |

**Industry choices:** AI & Machine Learning, FinTech, HealthTech, BioTech, EdTech, Cybersecurity, Space Tech, AgriTech, InsurTech, PropTech, LegalTech, MarTech, HR Tech, CleanTech, E-Commerce, SaaS, IoT, Blockchain/Web3, Gaming, Other

**Business model choices:** B2B, B2C, B2B2C, Direct to Consumer, Marketplace, Two-Sided Platform, Subscription, Freemium, Usage-Based, API-as-a-Service, Advertising, Revenue Share, White Label, Franchise, Aggregator, On-Demand, Other

### MarketAnalysis

| Field | Type | Description |
|-------|------|-------------|
| id | AutoField | Primary key |
| project | OneToOneField(Project) | FK to Project (CASCADE) |
| tam | DecimalField(15,2) | Total Addressable Market |
| sam | DecimalField(15,2) | Serviceable Addressable Market |
| som | DecimalField(15,2) | Serviceable Obtainable Market |
| trend_data | JSONField | Monthly trend data (60 points, `{"YYYY-MM": value}`) |
| growth_rate | DecimalField(5,2) | Annual growth rate (%) |
| created_at | DateTimeField | Auto-set on creation |

### Competitor

| Field | Type | Description |
|-------|------|-------------|
| id | AutoField | Primary key |
| project | ForeignKey(Project) | FK to Project (CASCADE) |
| name | CharField(200) | Competitor name |
| website | URLField | Competitor website (optional) |
| description | TextField | Competitor description |
| market_share | DecimalField(5,2) | Market share percentage |
| strength | TextField | Key strengths |
| weakness | TextField | Key weaknesses |
| position | CharField(50) | Leader / Challenger / Follower / Niche |
| funding | DecimalField(15,2) | Total funding amount |
| founded_year | IntegerField | Year founded |

### RiskAssessment

| Field | Type | Description |
|-------|------|-------------|
| id | AutoField | Primary key |
| project | OneToOneField(Project) | FK to Project (CASCADE) |
| overall_score | DecimalField(5,2) | Overall risk score (0-100) |
| market_risk | DecimalField(5,2) | Market risk score |
| financial_risk | DecimalField(5,2) | Financial risk score |
| competitive_risk | DecimalField(5,2) | Competitive risk score |
| operational_risk | DecimalField(5,2) | Operational risk score |
| risk_level | CharField(20) | Low / Medium / High / Critical |
| recommendations | JSONField | List of `{category, priority, title, description}` |
| created_at | DateTimeField | Auto-set on creation |

---

## ML Pipeline

### Feature Extraction

For a given project, the following features are extracted:

| Feature | Type | Source |
|---------|------|--------|
| industry | Categorical | `project.industry` |
| business_model | Categorical | `project.business_model` |
| budget | Numeric | `float(project.budget)` |
| target_market_length | Numeric | `len(target_market)` |
| description_length | Numeric | `len(description)` |

### Preprocessing

- Categorical features: OneHotEncoder (`handle_unknown='ignore'`, sparse=False)
- Numeric features: StandardScaler
- Combined via ColumnTransformer into a Pipeline

### Market Models (4 GradientBoosting Regressors)

| Target | Description |
|--------|-------------|
| tam | Total Addressable Market |
| sam | Serviceable Addressable Market |
| som | Serviceable Obtainable Market |
| growth_rate | Annual growth rate (%) |

**Hyperparameters:** n_estimators=200, max_depth=6, learning_rate=0.1, min_samples_split=10, min_samples_leaf=5, random_state=42

**Inference constraints:** tam >= 1M, sam >= 100K, som >= 10K; if sam > tam then sam = tam * 0.15; if som > sam then som = sam * 0.10

### Competitor Models (4 GradientBoosting Regressors)

| Target | Description |
|--------|-------------|
| n_competitors | Number of competitors (1-12) |
| avg_competitor_funding | Average funding per competitor |
| leader_count | Number of market leaders |
| challenger_count | Number of challengers |

**Hyperparameters:** n_estimators=150, max_depth=5, learning_rate=0.1, min_samples_split=10, min_samples_leaf=5, random_state=42

### Synthetic Data Generation

- Generates 2000 training samples (seed=42)
- Per-industry configuration table (20 industries) defines ranges for TAM, SAM ratio, SOM ratio, growth rate, competitor count, average funding, leader probability, and budget range
- Market shares sampled from Dirichlet distribution (alpha=2)
- Trend data: 60 monthly points with compound growth and Gaussian noise

### Training Command

```bash
python manage.py train_ml --samples 2000
```

### Model Files

Saved as joblib files under `analyzer/ml/models/`:
- `market_tam.joblib`, `market_sam.joblib`, `market_som.joblib`, `market_growth_rate.joblib`
- `competitor_n_competitors.joblib`, `competitor_avg_competitor_funding.joblib`, `competitor_leader_count.joblib`, `competitor_challenger_count.joblib`

---

## Risk Scoring Algorithm

The risk engine computes four sub-scores (each 0-100) and derives an overall score and level.

### Market Risk Score

| Condition | Points |
|-----------|--------|
| SOM/SAM ratio < 0.01 | +30 |
| SOM/SAM ratio < 0.05 | +22 |
| SOM/SAM ratio < 0.10 | +15 |
| SOM/SAM ratio < 0.20 | +8 |
| Growth rate < 0% | +25 |
| Growth rate < 3% | +18 |
| Growth rate < 5% | +12 |
| TAM < 500K | +20 |
| TAM < 1M | +15 |
| TAM < 5M | +10 |
| TAM < 10M | +5 |
| SAM/TAM ratio < 0.05 | +10 |

### Financial Risk Score

| Condition | Points |
|-----------|--------|
| Budget < 5K | +40 |
| Budget < 10K | +30 |
| Budget < 25K | +22 |
| Budget < 50K | +15 |
| Budget < 100K | +10 |
| Budget < 500K | +5 |
| Budget / Avg competitor funding < 0.05 | +30 |
| Budget / Avg competitor funding < 0.10 | +22 |
| Budget / Avg competitor funding < 0.25 | +15 |
| No competitors | +10 |
| Budget < 10K in AI/HealthTech/FinTech/IoT | +10 |

### Competitive Risk Score

| Condition | Points |
|-----------|--------|
| No competitors (default) | 35 |
| Per market leader | +12 |
| Per challenger | +6 |
| Total market share > 85% | +25 |
| Total market share > 70% | +18 |
| Total market share > 50% | +12 |
| More than 5 competitors | +8 |
| Avg funding > 10M | +15 |
| Avg funding > 5M | +10 |

### Operational Risk Score

| Condition | Points |
|-----------|--------|
| Description < 50 chars | +25 |
| Description < 100 chars | +15 |
| No target market | +20 |
| Target market < 20 chars | +10 |
| Industry risk: Blockchain 22, BioTech 22, Space 20, HealthTech 20, Gaming 18, FinTech/IoT 16, SaaS 6 |
| Business model risk: Marketplace 12, D2C 10, B2C 8, Subscription 4, B2B 5 |

### Overall Score and Level

```
overall = round((market + financial + competitive + operational) / 4, 2)

Level thresholds:
  < 25  --> Low
  < 50  --> Medium
  < 75  --> High
  >= 75 --> Critical
```

---

## Recommendation Engine

Recommendations are generated using threshold-based rules across five categories:

| Category | Trigger | Priority | Title |
|----------|---------|----------|-------|
| Market | market_risk > 60 | High | Validate Market Demand Urgently |
| Market | market_risk > 40 | High | Refine Market Sizing Strategy |
| Market | market_risk > 25 | Medium | Focus on Niche Segments |
| Market | market_risk > 15 | Low | Monitor Market Growth Trends |
| Financial | financial_risk > 60 | High | Secure Additional Funding Immediately |
| Financial | financial_risk > 40 | High | Develop Conservative Financial Model |
| Financial | financial_risk > 25 | Medium | Optimize Burn Rate |
| Financial | financial_risk > 15 | Low | Explore Revenue Diversification |
| Competitive | competitive_risk > 60 | High | Develop Strong Differentiation Strategy |
| Competitive | competitive_risk > 40 | High | Build Competitive Moats |
| Competitive | competitive_risk > 25 | Medium | Monitor Competitor Moves |
| Competitive | competitive_risk > 15 | Low | Explore Strategic Partnerships |
| Operational | operational_risk > 60 | High | Create Comprehensive Business Plan |
| Operational | operational_risk > 40 | High | Strengthen Team and Processes |
| Operational | operational_risk > 25 | Medium | Define Clear Milestones |
| Operational | operational_risk > 15 | Low | Implement Quality Assurance |
| General | overall > 60 | High | Conduct Full Risk Mitigation Review |
| General | overall > 40 | Medium | Establish Advisory Board |
| General | overall < 25 | Low | Strong Foundation - Focus on Execution |
| Technology | industry = AI/ML | Medium | AI/ML Specific: Data Strategy |
| Compliance | industry = FinTech | High | FinTech Specific: Regulatory Compliance |
| Compliance | industry = HealthTech | High | HealthTech Specific: HIPAA Compliance |

Each recommendation includes a category, priority level (High/Medium/Low), title, and detailed description with specific action items.

---

## Project Showcase

<div align="center">
  <img src="screenshots/Screenshot%201.jpg" width="48%" alt="Dashboard" />
  <img src="screenshots/Screenshot%202.jpg" width="48%" alt="Project Input" />
  <img src="screenshots/Screenshot%203.jpg" width="48%" alt="Market Analysis" />
  <img src="screenshots/Screenshot%204.jpg" width="48%" alt="Risk Assessment" />
  <img src="screenshots/Screenshot%205.jpg" width="48%" alt="Recommendations" />
</div>

---

## Getting Started

### Prerequisites

- Python 3.11+
- Git
- PostgreSQL (optional -- SQLite works for local development)

### Installation

```bash
git clone https://github.com/dhonith12/Smart-Failure-Detection.git
cd Smart-Failure-Detection

python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # macOS / Linux

pip install -r requirements.txt
```

### Database Configuration

By default the app connects to a local PostgreSQL database. You can override with SQLite for zero-config local runs:

```bash
# PostgreSQL (default)
export DATABASE_URL="postgresql://postgres:root@localhost:5432/smart_failure_db"

# SQLite (zero-config)
export DATABASE_URL="sqlite:///db.sqlite3"
```

### Run the Application

```bash
python manage.py migrate
python manage.py runserver
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in your browser.

### Optional: Load Demo Data

Populate the dashboard with 7 sample projects spanning low, medium, and high risk levels:

```bash
python manage.py load_demo_data
```

### Optional: Train ML Models

The app works without trained models (uses fallback generator), but you can train scikit-learn models for more consistent predictions:

```bash
python manage.py train_ml --samples 2000
```

### Optional: Create Admin Account

```bash
python manage.py createsuperuser
```

---

## Deployment on Render

The project is deployed on Render using a Blueprint (`render.yaml`) with automatic CI/CD via GitHub.

### Live Deployment

**URL:** [https://smart-failure-detection-x7mf.onrender.com](https://smart-failure-detection-x7mf.onrender.com)

### Deployment Steps

1. Push the repository to GitHub:
   ```bash
   git add .
   git commit -m "Your commit message"
   git push origin main
   ```

2. Go to [https://render.com](https://render.com) and sign up with GitHub (free, no credit card required).

3. In the Render dashboard, click **New > Blueprint**.

4. Select the **Smart-Failure-Detection** repository.

5. Click **Apply**. Render automatically provisions:
   - A free **PostgreSQL** database (`smart_failure_db`)
   - The web service with environment variables wired (`DATABASE_URL`, `SECRET_KEY`, `DEBUG=false`)

6. Wait for the build to complete -- the app goes live at:
   ```
   https://smart-failure-detection-x7mf.onrender.com
   ```

### Auto-Deploy on Push

Render redeploys the site automatically on every push to the `main` branch:

```bash
git add .
git commit -m "Latest changes"
git push origin main   # site updates automatically
```

### Render Blueprint Configuration

The `render.yaml` file defines:

```yaml
databases:
  - name: smart-failure-db
    plan: free
    databaseName: smart_failure_db

services:
  - type: web
    name: smart-failure-detection
    runtime: python
    plan: free
    buildCommand: ./build.sh
    startCommand: 'sh -c "python manage.py migrate --noinput && gunicorn smart_failure.wsgi:application --bind 0.0.0.0:${PORT:-8000}"'
    envVars:
      - key: DATABASE_URL (from database)
      - key: SECRET_KEY (auto-generated)
      - key: DEBUG (false)
      - key: ALLOWED_HOSTS (*)
      - key: WEB_CONCURRENCY (1)
```

### Free-Tier Notes

- The app sleeps after approximately 15 minutes of inactivity; the first visit after sleep takes 30-60 seconds to wake up.
- The free PostgreSQL database expires after 30 days. Upgrade to a paid plan for permanent data.
- Static files are served via WhiteNoise (no external static host required).

---

## Project Structure

```
DJANGO/
├── analyzer/                     # Main Django app
│   ├── ml/                       # Machine learning modules
│   │   ├── predict.py            # Prediction orchestration (3-tier pipeline)
│   │   ├── realtime.py           # Live Wikipedia + World Bank data fetch
│   │   ├── market_model.py       # TAM/SAM/SOM/growth ML model training
│   │   ├── competitor_model.py   # Competitor count/funding/position models
│   │   ├── data_generator.py     # Synthetic training data generator
│   │   ├── training_data.csv     # Pre-generated training dataset
│   │   └── models/               # Saved joblib model files
│   ├── management/
│   │   └── commands/
│   │       ├── load_demo_data.py # Load 7 demo projects with full analysis
│   │       └── train_ml.py       # Train ML models from synthetic data
│   ├── templatetags/
│   │   └── currency_filters.py   # Currency formatting template filters
│   ├── migrations/               # Database migrations
│   ├── models.py                 # Project, MarketAnalysis, Competitor, RiskAssessment
│   ├── views.py                  # All views + risk scoring + recommendation engines
│   ├── forms.py                  # ProjectForm (ModelForm)
│   ├── urls.py                   # App URL patterns
│   ├── admin.py                  # Django admin registration
│   └── tests.py                  # Test file (stub)
├── smart_failure/                # Django project configuration
│   ├── settings.py               # Settings (DB, security, static files)
│   ├── urls.py                   # Root URL configuration
│   ├── wsgi.py                   # WSGI entry point
│   └── asgi.py                   # ASGI entry point
├── static/                       # Static assets
│   ├── css/style.css             # Custom styles
│   ├── js/                       # Custom JavaScript
│   └── images/                   # Logo, favicon, screenshots
├── templates/                    # HTML templates
│   ├── base.html                 # Base template (nav, footer, theme toggle)
│   └── analyzer/
│       ├── dashboard.html        # Project dashboard
│       ├── project_input.html    # Create/edit project + market/competitor display
│       ├── risk_assessment.html  # Risk score visualization
│       └── recommendations.html  # Recommendations display
├── screenshots/                  # UI screenshots (5 images)
├── render.yaml                   # Render deployment blueprint
├── build.sh                      # Render build script
├── requirements.txt              # Python dependencies
├── runtime.txt                   # Python version pin (3.11.8)
├── manage.py                     # Django management script
├── db.sqlite3                    # SQLite database (local)
└── LICENSE                       # Apache License 2.0
```

---

## URL Routes

| URL Pattern | View | Name | Description |
|-------------|------|------|-------------|
| `/` | `dashboard` | `dashboard` | Project dashboard with stats and project list |
| `/dashboard/` | redirect | -- | Redirects to dashboard |
| `/project-input/` | `project_input` | `project_input` | Create/edit project, view market & competitor analysis |
| `/project/<id>/risk/` | `risk_assessment` | `risk_assessment` | Risk assessment with charts and scores |
| `/project/<id>/recommendations/` | `recommendations` | `recommendations` | Prioritized recommendations |
| `/project/<id>/delete/` | `project_delete` | `project_delete` | Delete project (POST only) |
| `/admin/` | Django admin | -- | Admin panel for CRUD operations |

### Query Parameters

| Parameter | Page | Effect |
|-----------|------|--------|
| `?project_id=<id>` | Project Input | Load existing project for editing |
| `?project_id=<id>&regenerate=1` | Project Input | Regenerate all ML predictions |
| `?recalculate=1` | Risk Assessment | Recompute risk scores |

---

## Developer Information

| Field | Details |
|-------|---------|
| **Developer** | Tirumalasetti Veera Naga Sai Dhoni |
| **GitHub** | [dhonith12](https://github.com/dhonith12) |
| **Project Repository** | [Smart-Failure-Detection](https://github.com/dhonith12/Smart-Failure-Detection) |
| **Instructor** | Mr. Badhusha S |
| **Course** | Infosys Springboard |
| **Deployment** | Render (render.com) |
| **Live Application** | [https://smart-failure-detection-x7mf.onrender.com](https://smart-failure-detection-x7mf.onrender.com) |

---

## License

Distributed under the [Apache License 2.0](LICENSE).

---

<div align="center">

**Built with Django, scikit-learn, and deployed on Render**

</div>
