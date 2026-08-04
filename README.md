<div align="center">

# 🚀 Smart Failure Detection

### AI-Powered Risk & Failure Detection System for New Projects and Startups

[![Live Demo](https://img.shields.io/badge/LIVE%20DEMO-Open%20App-46E3B7?style=for-the-badge&logo=render&logoColor=white)](https://smart-failure-detection-x7mf.onrender.com)
[![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Django 5.2](https://img.shields.io/badge/Django-5.2-092E20?logo=django)](https://www.djangoproject.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-18-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![scikit-learn](https://img.shields.io/badge/ML-scikit--learn-F7931E?logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![License](https://img.shields.io/badge/License-Apache%202.0-blue)](LICENSE)

**Live site:** [https://smart-failure-detection-x7mf.onrender.com](https://smart-failure-detection-x7mf.onrender.com)

---

## 📝 Abstract

Smart Failure Detection is an AI-powered web application designed to help founders, startups, and project owners evaluate the viability of their business ideas before committing significant resources. The system accepts basic project inputs — industry, business model, budget, target market, and project description — and automatically generates comprehensive **market analysis** (TAM/SAM/SOM sizing), **competitor landscape** (market share, funding, strengths, weaknesses), **risk assessment** (overall score 0–100 with market, financial, competitive, and operational sub-scores), and **actionable recommendations** (prioritized, categorized action items). Built with Django 5.2, scikit-learn, and PostgreSQL, the system uses a three-tier prediction pipeline: live web data from Wikipedia and World Bank APIs, trained ML models, and a deterministic fallback generator. The application features a modern responsive UI with dark/light theme support, multi-currency handling (INR, USD, EUR, GBP, JPY, AUD, CAD, SGD, AED), and is deployed on Render with automatic CI/CD on every push to GitHub.

---

## 📊 What It Does

Enter basic project details — industry, business model, budget, target market — and instantly get a complete **market analysis**, **competitor landscape**, **risk assessment**, and **actionable recommendations** powered by machine learning and live web data.

---

## 📑 Table of Contents

| # | Milestone | Section | Description |
|---|-----------|---------|-------------|
| 1 | **Dashboard** | [Abstract](#-abstract) | Project overview and objectives |
| 2 | **Project Input** | [What It Does](#-what-it-does) | Quick summary of the system |
| 3 | **Market Analysis** | [Key Features](#-key-features) | Complete feature list with descriptions |
| 4 | **Competitor Analysis** | [How It Works](#-how-it-works) | System workflow and prediction pipeline |
| 5 | **Risk Assessment** | [Tech Stack](#-tech-stack) | Technologies used across all layers |
| 6 | **Recommendations** | [Getting Started](#-getting-started) | Installation, setup, and local development |
| 7 | **ML Pipeline** | [Deploying to Production](#-deploying-to-production) | Render deployment and auto-deploy setup |
| 8 | **Database Schema** | [Project Structure](#-project-structure) | Directory layout and file descriptions |
| 9 | **API Integration** | [Pages](#-pages) | URL routes and page purposes |
| 10 | **Security** | [Documentation](#-documentation) | Related project documents |

---

## 📸 Project Showcase

<div align="center">
  <img src="screenshots/Screenshot%201.jpg" width="48%" alt="Dashboard" />
  <img src="screenshots/Screenshot%202.jpg" width="48%" alt="Project Input" />
  <img src="screenshots/Screenshot%203.jpg" width="48%" alt="Market Analysis" />
  <img src="screenshots/Screenshot%204.jpg" width="48%" alt="Risk Assessment" />
  <img src="screenshots/Screenshot%205.jpg" width="48%" alt="Recommendations" />
</div>

---

## 📑 Project Presentation

[![View Presentation](https://img.shields.io/badge/Download-Presentation%20(PPTX)-FF5722?style=for-the-badge&logo=microsoftpowerpoint&logoColor=white)](Smart_Failure_Detection_Presentation.pptx)

Download the full project presentation deck: [`Smart_Failure_Detection_Presentation.pptx`](Smart_Failure_Detection_Presentation.pptx)

---

## 🎯 Key Features

| Feature | Description |
|---------|-------------|
| **Project Dashboard** | Overview of all projects with total budget and risk counts |
| **Market Analysis** | TAM / SAM / SOM sizing, annual growth rate, and a 5-year trend chart |
| **Competitor Analysis** | Generated competitor landscape with market share, funding, competitive position, strengths, and weaknesses |
| **Risk Assessment** | Overall risk score (0–100) plus market, financial, competitive, and operational risk scores with a risk level (low / medium / high / critical) |
| **Recommendations** | Prioritized, categorized action items tailored to your project's industry and risk profile |
| **Live Data Mode** | Fetches real-time data from Wikipedia and World Bank APIs when available, and falls back to trained ML models or synthetic data when offline |
| **Multi-Currency Support** | INR, USD, EUR, GBP, JPY, AUD, CAD, SGD, AED |
| **Dark / Light Theme** | Modern Bootstrap 5 + Chart.js UI with persistent theme toggle |
| **Production-Ready** | Auto-deploys to the live site on every push to GitHub (Render) |

---

## 🔄 How It Works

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

---

## 🛠️ Tech Stack

| Layer | Technology |
| ----- | ---------- |
| Backend | Python 3.11, Django 5.2 |
| Database | PostgreSQL 18 (production), SQLite (optional local) |
| ML / Data | scikit-learn, pandas, numpy, joblib |
| HTTP / APIs | requests (Wikipedia, World Bank) |
| Frontend | HTML, CSS, JavaScript, Bootstrap 5, Chart.js |
| Production | Gunicorn, WhiteNoise, Render (free tier) |

---

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- Git
- PostgreSQL (or run with SQLite — see below)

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

By default the app connects to a local PostgreSQL database (`postgresql://postgres:root@localhost:5432/smart_failure_db`). You can override it with the `DATABASE_URL` environment variable:

```bash
# PostgreSQL
export DATABASE_URL="postgresql://USER:PASSWORD@localhost:5432/smart_failure_db"

# ...or use SQLite for a zero-config local run
export DATABASE_URL="sqlite:///db.sqlite3"
```

### Run the App

```bash
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000 in your browser.

### Optional: Load Demo Data

Populate the dashboard with sample projects and full analyses:

```bash
python manage.py load_demo_data
```

### Optional: Train ML Models

The app works without trained models (it uses a fallback generator), but you can train scikit-learn models for more consistent predictions:

```bash
python manage.py train_ml --samples 2000
```

---

## 🌐 Deploying to Production

This repository includes a **Render Blueprint** (`render.yaml`) that provisions a free PostgreSQL database and a free web service with **automatic deploys on every push**.

### Deployment Steps

1. Push this repository to your GitHub account.
2. Go to https://render.com and sign up with GitHub (free, no credit card).
3. In the Render dashboard click **New → Blueprint**.
4. Select the **Smart-Failure-Detection** repository.
5. Click **Apply**. Render creates and connects:
   - a free **PostgreSQL** database, and
   - the web service with env vars wired automatically (`DATABASE_URL`, `SECRET_KEY`, `DEBUG=false`).
6. Wait for the build to finish — your app is live at:
   ```
   https://smart-failure-detection-x7mf.onrender.com
   ```

### Auto-Deploy on Push

Render redeploys your site automatically whenever you push to the `main` branch. The deployed site always reflects the latest code in your GitHub repository:

```bash
git add .
git commit -m "My latest change"
git push origin main   # site updates automatically
```

### Free-Tier Notes

- The app sleeps after ~15 minutes of inactivity; the first visit after sleep takes ~30–60 seconds to wake up.
- The free PostgreSQL database expires after 30 days. Upgrade it (Basic ~$6/mo) to keep your data permanently.
- Create an admin account from the Render **Shell** tab:
  ```bash
  python manage.py createsuperuser
  ```

---

## 📁 Project Structure

```
DJANGO/
├── analyzer/                 # Main Django app
│   ├── ml/                   # Machine learning modules
│   │   ├── predict.py        # Prediction orchestration
│   │   ├── realtime.py       # Live Wikipedia/World Bank data fetch
│   │   ├── market_model.py   # TAM/SAM/SOM/growth ML models
│   │   ├── competitor_model.py
│   │   └── data_generator.py # Synthetic training data
│   ├── management/commands/  # load_demo_data, train_ml
│   ├── forms.py              # Project input form
│   ├── models.py             # Project, MarketAnalysis, Competitor, RiskAssessment
│   └── views.py              # Dashboard, input, risk, recommendations views
├── smart_failure/            # Django project config (settings, urls, wsgi)
├── static/                   # CSS, images, JS
├── templates/                # HTML templates (base + analyzer pages)
├── render.yaml               # Render deployment blueprint
├── build.sh                  # Render build script
├── requirements.txt
└── manage.py
```

---

## 📄 Pages

| URL | Purpose |
| --- | ------- |
| `/` | Dashboard |
| `/project-input/` | Create / edit a project and view its market + competitor analysis |
| `/project/<id>/risk/` | Risk assessment for a project |
| `/project/<id>/recommendations/` | Actionable recommendations |
| `/admin/` | Django admin panel |

---

## 📋 Documentation

| Document | Description |
|----------|-------------|
| [README.md](README.md) | This documentation file |
| [SRS.md](SRS.md) | Software Requirements Specification |
| [Smart_Failure_Detection_Presentation.pptx](Smart_Failure_Detection_Presentation.pptx) | Project presentation deck |

---

## 📜 License

Distributed under the [Apache License 2.0](LICENSE).

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

---

## 📞 Contact

**Project Development Team**

- GitHub: [dhonith12](https://github.com/dhonith12)
- Project Link: [https://github.com/dhonith12/Smart-Failure-Detection](https://github.com/dhonith12/Smart-Failure-Detection)

---

<div align="center">

**⭐ If you found this project helpful, please give it a star on GitHub! ⭐**

</div>
