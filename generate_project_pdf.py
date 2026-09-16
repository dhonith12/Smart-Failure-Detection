#!/usr/bin/env python
"""
Smart Failure Detection - Complete Project Learning Guide
Generates a comprehensive PDF to understand and rebuild the project from scratch.
"""
import os
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_failure.settings')

try:
    import django
    django.setup()
except Exception:
    pass

from xhtml2pdf import pisa
from django.template.loader import render_to_string
from django.http import HttpResponse

HTML_CONTENT = r"""
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
    body {
        font-family: Helvetica, Arial, sans-serif;
        font-size: 11px;
        line-height: 1.55;
        color: #1a1a1a;
    }
    h1 { font-size: 26px; color: #092E20; margin-top: 0; page-break-after: avoid; }
    h2 { font-size: 18px; color: #092E20; border-bottom: 2px solid #092E20; padding-bottom: 4px; margin-top: 22px; page-break-after: avoid; }
    h3 { font-size: 14px; color: #1a5276; margin-top: 14px; page-break-after: avoid; }
    h4 { font-size: 12px; color: #2c3e50; margin-top: 10px; page-break-after: avoid; }
    .cover { text-align: center; padding-top: 120px; page-break-after: always; }
    .cover h1 { font-size: 32px; color: #092E20; border: none; }
    .cover h2 { font-size: 18px; color: #555; border: none; margin-top: 10px; }
    .cover .subtitle { font-size: 13px; color: #777; margin-top: 30px; }
    .cover .line { width: 60%; margin: 30px auto; border: none; border-top: 3px solid #092E20; }
    .toc { page-break-after: always; }
    .toc h2 { border-bottom: 2px solid #092E20; }
    .toc ul { list-style: none; padding-left: 0; }
    .toc li { padding: 3px 0; border-bottom: 1px dotted #ccc; font-size: 11px; }
    .toc li span { float: right; color: #666; }
    pre {
        background: #f4f4f4;
        border: 1px solid #ddd;
        border-left: 3px solid #092E20;
        padding: 8px 10px;
        font-size: 9px;
        line-height: 1.4;
        overflow-wrap: break-word;
        white-space: pre-wrap;
        font-family: "Courier New", monospace;
        page-break-inside: avoid;
    }
    .note {
        background: #e8f5e9;
        border-left: 4px solid #2e7d32;
        padding: 8px 12px;
        margin: 10px 0;
        font-size: 10px;
        page-break-inside: avoid;
    }
    .warning {
        background: #fff3e0;
        border-left: 4px solid #e65100;
        padding: 8px 12px;
        margin: 10px 0;
        font-size: 10px;
        page-break-inside: avoid;
    }
    .step-box {
        background: #e3f2fd;
        border: 1px solid #90caf9;
        border-radius: 6px;
        padding: 10px 14px;
        margin: 10px 0;
        page-break-inside: avoid;
    }
    .step-num {
        display: inline-block;
        background: #1565c0;
        color: white;
        width: 24px; height: 24px;
        text-align: center;
        border-radius: 50%;
        font-weight: bold;
        font-size: 12px;
        line-height: 24px;
        margin-right: 6px;
    }
    table {
        width: 100%;
        border-collapse: collapse;
        margin: 8px 0;
        font-size: 10px;
        page-break-inside: avoid;
    }
    th {
        background: #092E20;
        color: white;
        padding: 6px 8px;
        text-align: left;
    }
    td {
        border: 1px solid #ddd;
        padding: 5px 8px;
    }
    tr:nth-child(even) { background: #f9f9f9; }
    .file-path { color: #1565c0; font-weight: bold; font-family: monospace; font-size: 10px; }
    .concept-box {
        background: #fafafa;
        border: 1px solid #e0e0e0;
        padding: 10px 14px;
        margin: 10px 0;
        page-break-inside: avoid;
    }
    ul, ol { margin: 4px 0; padding-left: 20px; }
    li { margin: 2px 0; }
    .page-break { page-break-before: always; }
    strong { color: #092E20; }
    code { background: #f0f0f0; padding: 1px 4px; font-family: monospace; font-size: 10px; }
</style>
</head>
<body>

<!-- ==================== COVER PAGE ==================== -->
<div class="cover">
    <h1>Smart Failure Detection</h1>
    <h2>Complete Project Learning Guide</h2>
    <hr class="line">
    <p class="subtitle">AI-Powered Risk &amp; Failure Detection System for Startups</p>
    <p class="subtitle">Django 5.2 | scikit-learn | PostgreSQL | Gemini/OpenAI | LangGraph</p>
    <br><br>
    <p class="subtitle"><strong>What This Guide Covers:</strong></p>
    <p class="subtitle" style="font-size:11px; text-align:left; width:60%; margin:10px auto;">
        1. Prerequisites and what to learn first<br>
        2. Project architecture explained from scratch<br>
        3. How each technology works (Django, ML, AI, LLM)<br>
        4. Step-by-step build order (Phase 1 to Phase 5)<br>
        5. Every file explained with code walkthrough<br>
        6. How to run, test, and deploy
    </p>
    <br><br>
    <p class="subtitle">Tirumalasetti Veera Naga Sai Dhoni<br>Infosys Springboard Project</p>
</div>

<!-- ==================== TABLE OF CONTENTS ==================== -->
<div class="toc">
<h2>Table of Contents</h2>
<ul>
    <li><strong>PART 1: PREREQUISITES</strong></li>
    <li>1.1 What You Need to Know Before Starting <span>3</span></li>
    <li>1.2 What is Django? Core Concepts <span>3</span></li>
    <li>1.3 What is Machine Learning? <span>4</span></li>
    <li>1.4 What are LLMs and AI Agents? <span>4</span></li>
    <li>1.5 Technology Stack Overview <span>5</span></li>
    <li><strong>PART 2: PROJECT OVERVIEW</strong></li>
    <li>2.1 What This Project Does <span>6</span></li>
    <li>2.2 System Architecture Diagram <span>6</span></li>
    <li>2.3 Database Schema (5 Tables) <span>7</span></li>
    <li>2.4 URL Routes Map <span>8</span></li>
    <li><strong>PART 3: BUILD ORDER (5 PHASES)</strong></li>
    <li>3.0 Phase 0 - Project Setup <span>9</span></li>
    <li>3.1 Phase 1 - Django Basics + Models <span>9</span></li>
    <li>3.2 Phase 2 - Views + Forms + Templates <span>12</span></li>
    <li>3.3 Phase 3 - ML Pipeline <span>16</span></li>
    <li>3.4 Phase 4 - AI Strategic Analysis <span>19</span></li>
    <li>3.5 Phase 5 - Deployment <span>22</span></li>
    <li><strong>PART 4: FILE-BY-FILE WALKTHROUGH</strong></li>
    <li>4.1 All Python Files Explained <span>23</span></li>
    <li>4.2 All Template Files Explained <span>26</span></li>
    <li>4.3 Static Files (CSS) <span>27</span></li>
    <li><strong>PART 5: HOW TO RUN</strong></li>
    <li>5.1 Local Development Setup <span>28</span></li>
    <li>5.2 Training ML Models <span>28</span></li>
    <li>5.3 Loading Demo Data <span>28</span></li>
    <li>5.4 Deploying to Render <span>29</span></li>
</ul>
</div>

<!-- ==================== PART 1: PREREQUISITES ==================== -->
<h2>PART 1: PREREQUISITES - What to Learn First</h2>

<h3>1.1 What You Need to Know Before Starting</h3>
<p>This project combines <strong>4 major technologies</strong>. Here is the exact learning order:</p>

<table>
<tr><th>Order</th><th>Topic</th><th>Why</th><th>Time to Learn</th></tr>
<tr><td>1</td><td>Python basics</td><td>Everything is written in Python</td><td>1-2 weeks</td></tr>
<tr><td>2</td><td>Django web framework</td><td>The entire web app is Django</td><td>2-3 weeks</td></tr>
<tr><td>3</td><td>HTML/CSS (Bootstrap 5)</td><td>Templates use Bootstrap</td><td>1 week</td></tr>
<tr><td>4</td><td>scikit-learn (basic ML)</td><td>ML prediction models</td><td>1-2 weeks</td></tr>
<tr><td>5</td><td>LLM APIs (Gemini/OpenAI)</td><td>AI recommendations</td><td>3-5 days</td></tr>
<tr><td>6</td><td>LangGraph basics</td><td>Agent workflow orchestration</td><td>2-3 days</td></tr>
</table>

<h3>1.2 What is Django? (Core Concepts You Must Know)</h3>
<div class="concept-box">
<p><strong>Django</strong> is a Python web framework that follows the <strong>MVT (Model-View-Template)</strong> pattern:</p>
<ul>
    <li><strong>Model</strong> = Database table definition (Python class -> SQL table)</li>
    <li><strong>View</strong> = Python function that handles a URL request, processes data, returns a response</li>
    <li><strong>Template</strong> = HTML file with special Django tags ({% %}) to show dynamic data</li>
    <li><strong>URL</strong> = Maps a web address (like /project/1/) to a specific view function</li>
    <li><strong>Form</strong> = Validates user input before saving to database</li>
    <li><strong>Migration</strong> = Automatic SQL file that creates/updates database tables</li>
</ul>
</div>

<p><strong>How a Django request works:</strong></p>
<pre>
User types URL in browser
    -> Django checks urls.py to find matching view function
    -> View function runs (queries database, processes data)
    -> View returns an HTML template with data filled in
    -> Browser renders the HTML page
</pre>

<h3>1.3 What is Machine Learning? (How This Project Uses It)</h3>
<div class="concept-box">
<p><strong>Machine Learning</strong> = Teaching a computer to make predictions from data.</p>
<p>This project uses <strong>supervised learning</strong> (train on known data, predict on new data):</p>
<ul>
    <li><strong>Training data:</strong> 2000 synthetic projects with known market sizes and competitor counts</li>
    <li><strong>Algorithm:</strong> GradientBoosting Regressor (builds decision trees, combines them)</li>
    <li><strong>Input features:</strong> industry, business_model, budget, target_market_length, description_length</li>
    <li><strong>Predictions:</strong> TAM, SAM, SOM, growth_rate, number_of_competitors, funding amounts</li>
</ul>
<p><strong>Key ML files:</strong> <code>data_generator.py</code> -> <code>market_model.py</code> / <code>competitor_model.py</code> -> <code>predict.py</code></p>
</div>

<h3>1.4 What are LLMs and AI Agents?</h3>
<div class="concept-box">
<p><strong>LLM (Large Language Model)</strong> = AI that understands and generates human text (like ChatGPT, Gemini).</p>
<p>This project uses LLMs to generate strategic business recommendations. It supports:</p>
<ul>
    <li><strong>Google Gemini</strong> (free API key available) - Primary LLM</li>
    <li><strong>OpenAI GPT-4o-mini</strong> (paid) - Backup LLM</li>
    <li><strong>Rule-Based Fallback</strong> (no API needed) - When no LLM is available</li>
</ul>
<p><strong>LangGraph Agent</strong> = A sequence of AI steps that run one after another:</p>
<pre>
Step 1: Gather project context
Step 2: Analyze risks with AI
Step 3: Generate strategic recommendations
Step 4: Create mitigation plan
Step 5: Synthesize go/no-go decision
</pre>
<p>Each step feeds its output into the next step, like a pipeline.</p>
</div>

<h3>1.5 Technology Stack Overview</h3>
<table>
<tr><th>Layer</th><th>Technology</th><th>File/Location</th></tr>
<tr><td>Backend</td><td>Python 3.11, Django 5.2</td><td>smart_failure/, analyzer/</td></tr>
<tr><td>Database</td><td>PostgreSQL (prod) / SQLite (local)</td><td>smart_failure/settings.py</td></tr>
<tr><td>ML Models</td><td>scikit-learn (GradientBoosting)</td><td>analyzer/ml/</td></tr>
<tr><td>LLM APIs</td><td>Gemini (google-genai), OpenAI</td><td>analyzer/ai/llm_client.py</td></tr>
<tr><td>Agent Framework</td><td>LangGraph, LangChain Core</td><td>analyzer/ai/agent_workflow.py</td></tr>
<tr><td>External Data</td><td>Wikipedia REST API, World Bank API</td><td>analyzer/ml/realtime.py</td></tr>
<tr><td>Frontend</td><td>Bootstrap 5.3, Chart.js, Custom CSS</td><td>templates/, static/</td></tr>
<tr><td>PDF Generation</td><td>xhtml2pdf</td><td>analyzer/views.py (project_pdf)</td></tr>
<tr><td>Deployment</td><td>Render (Gunicorn + WhiteNoise)</td><td>render.yaml, build.sh</td></tr>
</table>

<!-- ==================== PART 2: PROJECT OVERVIEW ==================== -->
<div class="page-break"></div>
<h2>PART 2: PROJECT OVERVIEW</h2>

<h3>2.1 What This Project Does</h3>
<p>Smart Failure Detection helps startup founders evaluate their business idea BEFORE investing money. The user enters:</p>
<ol>
    <li>Project name, industry (20 choices), business model (17 choices)</li>
    <li>Budget, target market, project description</li>
    <li>Currency (9 options: INR, USD, EUR, etc.)</li>
</ol>
<p>The system then automatically generates:</p>
<ol>
    <li><strong>Market Analysis</strong> - TAM/SAM/SOM sizing + 5-year trend data</li>
    <li><strong>Competitor Landscape</strong> - 3-12 competitors with market share, funding, strengths/weaknesses</li>
    <li><strong>Risk Assessment</strong> - Score 0-100 across 4 dimensions + SWOT analysis</li>
    <li><strong>Recommendations</strong> - Prioritized action items (High/Medium/Low)</li>
    <li><strong>AI Analysis</strong> - LLM-powered strategic plan with go/no-go decision</li>
</ol>

<h3>2.2 System Architecture</h3>
<pre>
+--------------------------------------------------+
|            PRESENTATION LAYER                    |
|  Django Templates + Bootstrap 5 + Chart.js       |
|  Pages: Dashboard, ProjectInput, Risk, Recs, AI  |
+--------------------------------------------------+
                       |
              HTTP (GET/POST)
                       |
+--------------------------------------------------+
|            APPLICATION LAYER                     |
|  analyzer/views.py (all view functions)          |
|  analyzer/forms.py (ProjectForm validation)      |
|  Risk scoring engine (4 functions in views.py)   |
|  Recommendation engine (in views.py)             |
+--------------------------------------------------+
            |                          |
+-------------------+    +-------------------------+
|   ML LAYER        |    |   AI / AGENT LAYER      |
| predict.py        |    | analyzer/ai/            |
|  -> realtime.py   |    |  llm_client.py          |
|  -> market_model  |    |  recommendation_engine  |
|  -> competitor_model|  |  mitigation_engine      |
|  -> fallback      |    |  agent_workflow.py      |
+-------------------+    +-------------------------+
            |                          |
+--------------------------------------------------+
|            DATA LAYER                            |
|  PostgreSQL / SQLite                             |
|  Models: Project, MarketAnalysis, Competitor,    |
|          RiskAssessment, AIRecommendation        |
+--------------------------------------------------+
</pre>

<h3>2.3 Database Schema (5 Tables)</h3>
<pre>
Project 1 --- 1 MarketAnalysis
Project 1 --- N Competitor
Project 1 --- 1 RiskAssessment
Project 1 --- N AIRecommendation
</pre>

<table>
<tr><th>Model</th><th>Key Fields</th><th>Relationship</th></tr>
<tr><td><strong>Project</strong></td><td>name, industry (20 choices), business_model (17 choices), currency, target_market, budget, description, created_at</td><td>Parent table</td></tr>
<tr><td><strong>MarketAnalysis</strong></td><td>project (FK), tam, sam, som, growth_rate, trend_data (JSON)</td><td>1-to-1 with Project</td></tr>
<tr><td><strong>Competitor</strong></td><td>project (FK), name, website, market_share, strength, weakness, position, funding, founded_year</td><td>Many-to-1 with Project</td></tr>
<tr><td><strong>RiskAssessment</strong></td><td>project (FK), overall_score, market_risk, financial_risk, competitive_risk, operational_risk, risk_level, recommendations (JSON), swot (JSON)</td><td>1-to-1 with Project</td></tr>
<tr><td><strong>AIRecommendation</strong></td><td>project (FK), source, provider, status, strategic_recommendations (JSON), mitigation_plan (JSON), synthesis (JSON), executive_summary, confidence_level, processing_time_ms</td><td>Many-to-1 with Project</td></tr>
</table>

<h3>2.4 URL Routes Map</h3>
<table>
<tr><th>URL Pattern</th><th>View Function</th><th>Purpose</th></tr>
<tr><td><code>/</code></td><td>dashboard</td><td>Home page - list all projects with stats</td></tr>
<tr><td><code>/project-input/</code></td><td>project_input</td><td>Create/edit project form + auto-run ML predictions</td></tr>
<tr><td><code>/project/&lt;id&gt;/</code></td><td>project_detail</td><td>View full project details with charts</td></tr>
<tr><td><code>/project/&lt;id&gt;/risk/</code></td><td>risk_assessment</td><td>Risk scores with radar chart + SWOT</td></tr>
<tr><td><code>/project/&lt;id&gt;/recommendations/</code></td><td>recommendations</td><td>Prioritized recommendation cards</td></tr>
<tr><td><code>/project/&lt;id&gt;/ai-analysis/</code></td><td>ai_analysis</td><td>AI strategic analysis page</td></tr>
<tr><td><code>/project/&lt;id&gt;/ai-analysis/run/</code></td><td>run_ai_analysis</td><td>Trigger LangGraph agent workflow (POST)</td></tr>
<tr><td><code>/project/&lt;id&gt;/download-pdf/</code></td><td>project_pdf</td><td>Download PDF report of the project</td></tr>
<tr><td><code>/project/&lt;id&gt;/delete/</code></td><td>project_delete</td><td>Delete a project (POST only)</td></tr>
<tr><td><code>/api/project/&lt;id&gt;/ai-analysis/</code></td><td>api_ai_analysis</td><td>JSON API for AI analysis</td></tr>
</table>

<!-- ==================== PART 3: BUILD ORDER ==================== -->
<div class="page-break"></div>
<h2>PART 3: BUILD ORDER - Step by Step (5 Phases)</h2>
<p>Follow this exact order. Each phase builds on the previous one.</p>

<!-- PHASE 0 -->
<h3>Phase 0: Project Setup (Day 1)</h3>
<div class="step-box">
<span class="step-num">1</span> <strong>Create project folder and virtual environment</strong>
<pre>
mkdir smart_failure_detection
cd smart_failure_detection
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # Mac/Linux
</pre>
</div>

<div class="step-box">
<span class="step-num">2</span> <strong>Install Django and core dependencies</strong>
<pre>
pip install Django==5.2.10 psycopg2-binary dj-database-url
pip install whitenoise gunicorn
pip install requests numpy pandas scikit-learn joblib
pip install xhtml2pdf
</pre>
</div>

<div class="step-box">
<span class="step-num">3</span> <strong>Create Django project and app</strong>
<pre>
django-admin startproject smart_failure .
python manage.py startapp analyzer
</pre>
<p>This creates the folder structure:</p>
<pre>
DJANGO/
  smart_failure/        # Project settings (auto-created)
    settings.py
    urls.py
    wsgi.py
    asgi.py
  analyzer/             # Our main app (auto-created)
    models.py
    views.py
    admin.py
    apps.py
    tests.py
  manage.py
</pre>
</div>

<div class="step-box">
<span class="step-num">4</span> <strong>Configure settings.py</strong>
<p>Edit <span class="file-path">smart_failure/settings.py</span>:</p>
<ul>
    <li>Add <code>'analyzer'</code> to INSTALLED_APPS</li>
    <li>Set up database (SQLite for local dev)</li>
    <li>Configure static files with WhiteNoise</li>
    <li>Set TEMPLATES DIRS to <code>BASE_DIR / 'templates'</code></li>
    <li>Set STATICFILES_DIRS to <code>BASE_DIR / 'static'</code></li>
</ul>
</div>

<!-- PHASE 1 -->
<h3>Phase 1: Models + Admin (Day 2-3)</h3>
<p><strong>What you learn:</strong> Django ORM, models, migrations, admin panel</p>

<div class="step-box">
<span class="step-num">5</span> <strong>Define the 5 database models</strong>
<p>Edit <span class="file-path">analyzer/models.py</span> - Create these 5 models:</p>
<ul>
    <li><strong>Project</strong> - name, industry (CharField with 20 choices), business_model (CharField with 17 choices), currency (9 choices), target_market, budget (DecimalField), description (TextField), timestamps</li>
    <li><strong>MarketAnalysis</strong> - OneToOneField to Project, tam, sam, som (all DecimalField), trend_data (JSONField), growth_rate</li>
    <li><strong>Competitor</strong> - ForeignKey to Project, name, website, description, market_share, strength, weakness, position (leader/challenger/follower/niche), funding, founded_year</li>
    <li><strong>RiskAssessment</strong> - OneToOneField to Project, overall_score + 4 sub-scores, risk_level (low/medium/high/critical), recommendations (JSONField), swot (JSONField)</li>
    <li><strong>AIRecommendation</strong> - ForeignKey to Project, source, provider, status, strategic_recommendations (JSONField), mitigation_plan (JSONField), synthesis (JSONField), executive_summary, confidence_level, processing_time_ms</li>
</ul>
<p><strong>Key Django concepts used:</strong></p>
<ul>
    <li><code>models.CharField(max_length=200)</code> = short text with max length</li>
    <li><code>models.DecimalField(max_digits=15, decimal_places=2)</code> = exact numbers</li>
    <li><code>models.JSONField(default=dict)</code> = stores JSON (dict/list)</li>
    <li><code>models.OneToOneField(Project, on_delete=CASCADE)</code> = one record per project, deleted when project is deleted</li>
    <li><code>models.ForeignKey(Project, on_delete=CASCADE)</code> = many records per project</li>
    <li><code>auto_now_add=True</code> = set once when created; <code>auto_now=True</code> = updated every save</li>
    <li><code>related_name='competitors'</code> = allows <code>project.competitors.all()</code></li>
</ul>
</div>

<div class="step-box">
<span class="step-num">6</span> <strong>Run migrations</strong>
<pre>
python manage.py makemigrations analyzer
python manage.py migrate
</pre>
<p>This creates the actual database tables.</p>
</div>

<div class="step-box">
<span class="step-num">7</span> <strong>Register models in admin</strong>
<p>Edit <span class="file-path">analyzer/admin.py</span> - Register all 5 models with list_display, list_filter, search_fields. This gives you a nice admin panel at /admin/.</p>
</div>

<div class="step-box">
<span class="step-num">8</span> <strong>Create superuser</strong>
<pre>
python manage.py createsuperuser
python manage.py runserver
</pre>
<p>Visit http://127.0.0.1:8000/admin/ to verify all models appear.</p>
</div>

<!-- PHASE 2 -->
<div class="page-break"></div>
<h3>Phase 2: Views + Forms + Templates (Day 3-7)</h3>
<p><strong>What you learn:</strong> Django views, forms, template inheritance, Bootstrap, Chart.js</p>

<div class="step-box">
<span class="step-num">9</span> <strong>Create the URL configuration</strong>
<p>Edit <span class="file-path">analyzer/urls.py</span> - Define all URL patterns:</p>
<pre>
from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('project-input/', views.project_input, name='project_input'),
    path('project/&lt;int:project_id&gt;/risk/', views.risk_assessment, name='risk_assessment'),
    path('project/&lt;int:project_id&gt;/recommendations/', views.recommendations, name='recommendations'),
    path('project/&lt;int:project_id&gt;/ai-analysis/', views.ai_analysis, name='ai_analysis'),
    path('project/&lt;int:project_id&gt;/ai-analysis/run/', views.run_ai_analysis, name='run_ai_analysis'),
    path('project/&lt;int:project_id&gt;/download-pdf/', views.project_pdf, name='project_pdf'),
    path('project/&lt;int:project_id&gt;/delete/', views.project_delete, name='project_delete'),
    path('project/&lt;int:project_id&gt;/', views.project_detail, name='project_detail'),
]
</pre>
<p>Then edit <span class="file-path">smart_failure/urls.py</span> to include analyzer URLs:</p>
<pre>
from django.urls import path, include
urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('analyzer.urls')),
]
</pre>
</div>

<div class="step-box">
<span class="step-num">10</span> <strong>Create the ProjectForm</strong>
<p>Edit <span class="file-path">analyzer/forms.py</span>:</p>
<pre>
from django import forms
from .models import Project

class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['name', 'industry', 'business_model', 'currency',
                  'target_market', 'budget', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'industry': forms.Select(attrs={'class': 'form-select'}),
            # ... all fields get Bootstrap CSS classes
        }
</pre>
<p><strong>Key concept:</strong> <code>ModelForm</code> automatically creates form fields from model definition. <code>form.save()</code> creates/updates the database record.</p>
</div>

<div class="step-box">
<span class="step-num">11</span> <strong>Write the view functions</strong>
<p>Edit <span class="file-path">analyzer/views.py</span> - Start with these functions:</p>
<ul>
    <li><strong><code>dashboard(request)</code></strong> - Queries all projects, calculates stats, renders dashboard.html</li>
    <li><strong><code>project_input(request)</code></strong> - Handles GET (show form) and POST (save form + run predictions)</li>
    <li><strong><code>risk_assessment(request, project_id)</code></strong> - Shows risk scores and SWOT analysis</li>
    <li><strong><code>recommendations(request, project_id)</code></strong> - Shows prioritized recommendations</li>
    <li><strong><code>project_detail(request, project_id)</code></strong> - Shows full project with all data</li>
    <li><strong><code>project_delete(request, project_id)</code></strong> - POST-only delete</li>
</ul>
<p><strong>Key pattern used in every view:</strong></p>
<pre>
def my_view(request, project_id):
    project = get_object_or_404(Project, pk=project_id)  # get or 404
    # ... process data ...
    return render(request, 'template.html', {'project': project})
</pre>
</div>

<div class="step-box">
<span class="step-num">12</span> <strong>Create the base template</strong>
<p>Create <span class="file-path">templates/base.html</span> - This is the master layout that ALL pages extend:</p>
<ul>
    <li>Includes Bootstrap 5.3 CSS/JS from CDN</li>
    <li>Includes Bootstrap Icons and Chart.js from CDN</li>
    <li>Has the navigation bar with links to all pages</li>
    <li>Has the dark/light theme toggle (JavaScript)</li>
    <li>Has footer with copyright</li>
    <li>Uses <code>{% block content %}{% endblock %}</code> for child templates to fill in</li>
    <li>Uses <code>{% block scripts %}{% endblock %}</code> for page-specific JavaScript</li>
</ul>
</div>

<div class="step-box">
<span class="step-num">13</span> <strong>Create page templates</strong>
<p>Create these files in <span class="file-path">templates/analyzer/</span>:</p>
<ul>
    <li><strong>dashboard.html</strong> - Stats cards (total projects, budget, risk count) + project table + Chart.js bar chart</li>
    <li><strong>project_input.html</strong> - Bootstrap form + step indicator + market analysis cards + competitor table</li>
    <li><strong>risk_assessment.html</strong> - Radar chart (Chart.js) + score progress bars + SWOT grid</li>
    <li><strong>recommendations.html</strong> - Cards grouped by category with priority badges</li>
    <li><strong>ai_analysis.html</strong> - AI results display + "Run AI Analysis" button + synthesis cards</li>
    <li><strong>project_detail.html</strong> - Full project overview with all sections</li>
    <li><strong>project_pdf.html</strong> - PDF-specific template (no external resources, uses ASCII currency symbols)</li>
</ul>
</div>

<div class="step-box">
<span class="step-num">14</span> <strong>Create custom template filters</strong>
<p>Create <span class="file-path">analyzer/templatetags/currency_filters.py</span>:</p>
<ul>
    <li><code>currency_format</code> - Formats numbers like 1500000000 as "Rs.150.0Cr" (INR) or "$1.5B" (USD)</li>
    <li><code>currency_pdf</code> - ASCII-safe version for PDF generation (Helvetica can't render unicode symbols)</li>
    <li><code>pdf_safe</code> - Replaces unicode currency symbols (Rs. for rupee, EUR for euro, etc.)</li>
    <li><code>human_format</code> - Simple number formatting (1500000 -> 15.0L)</li>
</ul>
</div>

<div class="step-box">
<span class="step-num">15</span> <strong>Write the risk scoring engine</strong>
<p>Add these functions to <span class="file-path">analyzer/views.py</span>:</p>
<ul>
    <li><code>_calc_market_risk(project)</code> - Checks SOM/SAM ratio, growth rate, TAM size, SAM/TAM ratio. Returns 0-100.</li>
    <li><code>_calc_financial_risk(project)</code> - Checks budget vs competitors funding, budget thresholds. Returns 0-100.</li>
    <li><code>_calc_competitive_risk(project)</code> - Counts leaders/challengers, total market share, avg funding. Returns 0-100.</li>
    <li><code>_calc_operational_risk(project)</code> - Checks description length, target market, industry risk, business model risk. Returns 0-100.</li>
    <li><code>_create_risk_assessment(project)</code> - Calls all 4, calculates overall, determines level (low/medium/high/critical), generates recommendations + SWOT.</li>
    <li><code>_generate_recommendations(...)</code> - Threshold-based rules that trigger specific advice (e.g., market_risk > 60 -> "Validate Market Demand Urgently").</li>
    <li><code>_generate_swot(...)</code> - Generates SWOT analysis based on all risk scores and project data.</li>
</ul>
</div>

<div class="step-box">
<span class="step-num">16</span> <strong>Create the CSS file</strong>
<p>Create <span class="file-path">static/css/style.css</span> (780 lines) with:</p>
<ul>
    <li>CSS variables for dark/light themes using <code>[data-bs-theme="dark"]</code> and <code>[data-bs-theme="light"]</code></li>
    <li>Card styles, stat cards, step indicator, form controls</li>
    <li>Navbar, footer, theme toggle button styles</li>
    <li>Responsive breakpoints for mobile (575px, 768px, 991px)</li>
    <li>Table responsive stacking on mobile</li>
    <li>Chart container sizing</li>
</ul>
</div>

<!-- PHASE 3 -->
<div class="page-break"></div>
<h3>Phase 3: ML Pipeline (Day 7-10)</h3>
<p><strong>What you learn:</strong> scikit-learn, GradientBoosting, data generation, prediction pipelines</p>

<div class="step-box">
<span class="step-num">17</span> <strong>Create the ML folder structure</strong>
<pre>
analyzer/ml/
    __init__.py
    data_generator.py      # Generate 2000 training samples
    market_model.py        # Train TAM/SAM/SOM/growth models
    competitor_model.py    # Train competitor count/funding models
    predict.py             # Prediction orchestration (3-tier pipeline)
    realtime.py            # Live data from Wikipedia + World Bank APIs
    models/                # Saved .joblib model files
        __init__.py
</pre>
</div>

<div class="step-box">
<span class="step-num">18</span> <strong>Build the synthetic data generator</strong>
<p>Create <span class="file-path">analyzer/ml/data_generator.py</span>:</p>
<ul>
    <li>Define INDUSTRY_CONFIG dict with 20 industries, each with TAM ranges, SAM/SOM ratios, growth ranges, competitor counts, funding ranges, budget ranges</li>
    <li><code>generate_dataset(n_samples=2000)</code> - For each sample: pick random industry + business model, generate budget, compute TAM/SAM/SOM, create competitors with Dirichlet-distributed market shares, generate 60-month trend data with compound growth + noise</li>
    <li><code>save_dataset(records)</code> - Saves to CSV for model training</li>
</ul>
<p><strong>Key ML concept:</strong> We generate synthetic data because real startup data is proprietary. The generated data follows realistic patterns defined in INDUSTRY_CONFIG.</p>
</div>

<div class="step-box">
<span class="step-num">19</span> <strong>Build the market prediction models</strong>
<p>Create <span class="file-path">analyzer/ml/market_model.py</span>:</p>
<pre>
# Feature preprocessing pipeline:
preprocessor = ColumnTransformer([
    ('cat', OneHotEncoder(handle_unknown='ignore'), ['industry', 'business_model']),
    ('num', StandardScaler(), ['budget', 'target_market_length', 'description_length']),
])

# For each target (TAM, SAM, SOM, growth_rate):
model = Pipeline([
    ('preprocessor', preprocessor),
    ('regressor', GradientBoostingRegressor(
        n_estimators=200, max_depth=6, learning_rate=0.1,
        min_samples_split=10, min_samples_leaf=5, random_state=42
    )),
])
model.fit(X_train, y_train)
</pre>
<p><strong>What this does:</strong> Converts categorical text (industry names) into numbers (OneHotEncoder), scales numbers (StandardScaler), then trains a GradientBoosting model to predict market metrics.</p>
</div>

<div class="step-box">
<span class="step-num">20</span> <strong>Build the competitor prediction models</strong>
<p>Create <span class="file-path">analyzer/ml/competitor_model.py</strong> - Same structure as market_model.py but predicts: n_competitors, avg_competitor_funding, leader_count, challenger_count.</p>
</div>

<div class="step-box">
<span class="step-num">21</span> <strong>Build the 3-tier prediction orchestrator</strong>
<p>Create <span class="file-path">analyzer/ml/predict.py</span>:</p>
<pre>
def predict_market_analysis(project):
    # Tier 1: Try live web data (Wikipedia + World Bank API)
    live = fetch_realtime_market_data(project)
    if live:
        return live

    # Tier 2: Use trained ML models
    models = load_market_models()
    if models:
        features = _extract_features(project)
        X = pd.DataFrame([features])
        tam = models['tam'].predict(X)[0]
        # ... apply constraints (tam >= 1M, sam >= 100K, etc.)
        return result

    # Tier 3: Deterministic fallback
    return _fallback_market_analysis(project)
</pre>
<p>This ensures the system ALWAYS produces results, even offline.</p>
</div>

<div class="step-box">
<span class="step-num">22</span> <strong>Build the realtime data fetcher</strong>
<p>Create <span class="file-path">analyzer/ml/realtime.py</span>:</p>
<ul>
    <li>Wikipedia REST API: Fetches industry summary text (e.g., "Artificial_intelligence")</li>
    <li>World Bank API: Fetches global GDP growth rate</li>
    <li>If both APIs respond successfully, generates market data using real-world growth figures</li>
    <li>Automatically falls back to ML models if APIs fail</li>
</ul>
</div>

<div class="step-box">
<span class="step-num">23</span> <strong>Connect ML to views</strong>
<p>Add <code>_run_ml_predictions(project)</code> to views.py - This function:</p>
<ul>
    <li>Deletes old predictions for this project</li>
    <li>Calls <code>predict_market_analysis(project)</code> and saves to MarketAnalysis</li>
    <li>Calls <code>predict_competitors(project)</code> and creates Competitor records</li>
    <li>Calls <code>_create_risk_assessment(project)</code></li>
    <li>Is called automatically when user submits the project form</li>
</ul>
</div>

<div class="step-box">
<span class="step-num">24</span> <strong>Create management commands</strong>
<p>Create <span class="file-path">analyzer/management/commands/train_ml.py</span> - Django management command that generates data + trains models + saves .joblib files:</p>
<pre>
python manage.py train_ml --samples 2000
</pre>
<p>Create <span class="file-path">analyzer/management/commands/load_demo_data.py</span> - Loads 7 pre-defined demo projects (2 low-risk, 3 medium-risk, 2 high-risk) with full analysis.</p>
</div>

<!-- PHASE 4 -->
<div class="page-break"></div>
<h3>Phase 4: AI Strategic Analysis (Day 10-14)</h3>
<p><strong>What you learn:</strong> LLM APIs, prompt engineering, LangGraph agents, graceful degradation</p>

<div class="step-box">
<span class="step-num">25</span> <strong>Install AI dependencies</strong>
<pre>
pip install google-genai openai langgraph langchain-core
</pre>
</div>

<div class="step-box">
<span class="step-num">26</span> <strong>Build the LLM client abstraction</strong>
<p>Create <span class="file-path">analyzer/ai/llm_client.py</span>:</p>
<ul>
    <li><strong>BaseLLMClient</strong> (ABC) - Abstract base with <code>generate()</code> and <code>generate_json()</code></li>
    <li><strong>GeminiClient</strong> - Uses google-genai library, gemini-3.6-flash model, retries on transient errors (503, 429)</li>
    <li><strong>OpenAIClient</strong> - Uses openai library, gpt-4o-mini model</li>
    <li><strong>FallbackClient</strong> - Raises ConnectionError (triggers rule-based fallback)</li>
    <li><strong>get_llm_client()</strong> - Factory singleton: tries Gemini first, then OpenAI, then Fallback</li>
</ul>
<p><strong>Key pattern:</strong> The project NEVER breaks if no API key is set. Everything falls back to deterministic rules.</p>
</div>

<div class="step-box">
<span class="step-num">27</span> <strong>Build the recommendation engine</strong>
<p>Create <span class="file-path">analyzer/ai/recommendation_engine.py</span>:</p>
<ul>
    <li><code>_build_project_context(project)</code> - Builds a text brief of the project (all inputs + market + competitors + risk scores)</li>
    <li><strong>AI path:</strong> Sends the brief to LLM with a prompt: "You are a senior business strategy consultant. Generate 5-8 strategic recommendations." Parses JSON response.</li>
    <li><strong>Fallback path:</strong> Generates recommendations based on risk thresholds (e.g., financial_risk > 40 -> "Secure Bridge Funding").</li>
    <li>Each recommendation has: category, priority, title, description, expected_impact, timeline</li>
</ul>
</div>

<div class="step-box">
<span class="step-num">28</span> <strong>Build the mitigation engine</strong>
<p>Create <span class="file-path">analyzer/ai/mitigation_engine.py</span>:</p>
<ul>
    <li><strong>AI path:</strong> Sends project context to LLM: "Generate a comprehensive mitigation and improvement plan." Returns mitigations, quick_wins, long_term_initiatives, dependencies.</li>
    <li><strong>Fallback path:</strong> For each risk dimension scoring > 25, generates: strategy_name, 5 action_items, resources_needed, timeline_days, success_criteria, cost_estimate, risk_reduction.</li>
</ul>
</div>

<div class="step-box">
<span class="step-num">29</span> <strong>Build the LangGraph agent workflow</strong>
<p>Create <span class="file-path">analyzer/ai/agent_workflow.py</span>:</p>
<pre>
# Define shared state
class AgentState(TypedDict):
    project_id: int
    context: str
    risk_summary: Dict
    strategic_recommendations: Dict
    mitigation_plan: Dict
    final_output: Dict
    errors: List[str]

# Build the graph
workflow = StateGraph(AgentState)
workflow.add_node("context_gather", _gather_context)
workflow.add_node("risk_analysis", _analyze_risk)
workflow.add_node("strategic_recommendations", _generate_strategic_recs)
workflow.add_node("mitigation_planning", _generate_mitigation)
workflow.add_node("synthesis", _synthesize_results)

# Wire: context -> risk -> strategy -> mitigation -> synthesis -> END
workflow.set_entry_point("context_gather")
# ... add_conditional_edges ...
workflow.add_edge("synthesis", END)
graph = workflow.compile()
</pre>
<p><strong>Each node function:</strong></p>
<ol>
    <li><code>_gather_context</code> - Loads project from DB, builds text context, extracts risk summary</li>
    <li><code>_analyze_risk</code> - Sends risk data to LLM for analysis insights</li>
    <li><code>_generate_strategic_recs</code> - Calls AIRecommendationEngine</li>
    <li><code>_generate_mitigation</code> - Calls MitigationEngine</li>
    <li><code>_synthesize_results</code> - Generates go/no-go decision, top priorities, expected outcome</li>
</ol>
</div>

<div class="step-box">
<span class="step-num">30</span> <strong>Wire AI analysis into views</strong>
<p>Add to <span class="file-path">analyzer/views.py</span>:</p>
<ul>
    <li><code>ai_analysis(request, project_id)</code> - Shows AI analysis page with existing results</li>
    <li><code>run_ai_analysis(request, project_id)</code> - POST handler: runs the agent workflow, times it, saves AIRecommendation to DB</li>
    <li><code>api_ai_analysis(request, project_id)</code> - JSON API version of the above</li>
    <li><code>project_pdf(request, project_id)</code> - Uses xhtml2pdf to generate PDF report</li>
</ul>
</div>

<!-- PHASE 5 -->
<h3>Phase 5: Polish + Deployment (Day 14-16)</h3>
<div class="step-box">
<span class="step-num">31</span> <strong>Add PDF generation</strong>
<p>Create <span class="file-path">templates/analyzer/project_pdf.html</span> - A special template for PDF output that:</p>
<ul>
    <li>Uses ASCII-safe currency symbols (no unicode)</li>
    <li>Has inline CSS (no external files for xhtml2pdf)</li>
    <li>Includes project info, market analysis, competitors table, risk scores, recommendations, SWOT</li>
</ul>
</div>

<div class="step-box">
<span class="step-num">32</span> <strong>Deployment files</strong>
<p>Create these files for Render deployment:</p>
<ul>
    <li><span class="file-path">render.yaml</span> - Defines PostgreSQL database + web service with env vars</li>
    <li><span class="file-path">build.sh</span> - <code>pip install -r requirements.txt</code> + <code>python manage.py collectstatic</code></li>
    <li><span class="file-path">requirements.txt</span> - All Python dependencies</li>
    <li><span class="file-path">runtime.txt</span> - Python version (3.11.8)</li>
</ul>
</div>

<!-- ==================== PART 4: FILE-BY-FILE ==================== -->
<div class="page-break"></div>
<h2>PART 4: FILE-BY-FILE WALKTHROUGH</h2>

<h3>4.1 All Python Files</h3>
<table>
<tr><th>File</th><th>Lines</th><th>Purpose</th></tr>
<tr><td class="file-path">manage.py</td><td>22</td><td>Django CLI entry point. Sets DJANGO_SETTINGS_MODULE and runs commands.</td></tr>
<tr><td class="file-path">smart_failure/settings.py</td><td>210</td><td>All configuration: DB, installed apps, middleware, static files, security, AI config, logging.</td></tr>
<tr><td class="file-path">smart_failure/urls.py</td><td>20</td><td>Root URL config. Includes admin/ and analyzer app URLs. Custom 404/500 handlers.</td></tr>
<tr><td class="file-path">smart_failure/wsgi.py</td><td>16</td><td>WSGI entry point for production server (Gunicorn).</td></tr>
<tr><td class="file-path">analyzer/apps.py</td><td>6</td><td>App configuration. Just registers the analyzer app.</td></tr>
<tr><td class="file-path">analyzer/models.py</td><td>211</td><td>5 database models with choice tuples, helper methods, __str__.</td></tr>
<tr><td class="file-path">analyzer/forms.py</td><td>34</td><td>ProjectForm (ModelForm) with Bootstrap CSS widgets.</td></tr>
<tr><td class="file-path">analyzer/admin.py</td><td>37</td><td>Registers all 5 models in Django admin with list_display, filters, search.</td></tr>
<tr><td class="file-path">analyzer/urls.py</td><td>17</td><td>All URL patterns mapping URLs to view functions.</td></tr>
<tr><td class="file-path">analyzer/views.py</td><td>912</td><td>ALL view functions + risk scoring engine + recommendation engine + SWOT generator + AI analysis views + PDF generation.</td></tr>
<tr><td class="file-path">analyzer/templatetags/currency_filters.py</td><td>113</td><td>Custom template filters for currency formatting in web and PDF contexts.</td></tr>
<tr><td class="file-path">analyzer/ml/data_generator.py</td><td>553</td><td>Generates 2000 synthetic training records with realistic industry patterns.</td></tr>
<tr><td class="file-path">analyzer/ml/market_model.py</td><td>88</td><td>Trains 4 GradientBoosting models for TAM/SAM/SOM/growth_rate. Saves as joblib.</td></tr>
<tr><td class="file-path">analyzer/ml/competitor_model.py</td><td>88</td><td>Trains 4 GradientBoosting models for competitor metrics. Saves as joblib.</td></tr>
<tr><td class="file-path">analyzer/ml/predict.py</td><td>317</td><td>3-tier prediction orchestrator: live API -> ML models -> fallback. Builds competitor lists.</td></tr>
<tr><td class="file-path">analyzer/ml/realtime.py</td><td>109</td><td>Fetches live data from Wikipedia REST API and World Bank API.</td></tr>
<tr><td class="file-path">analyzer/ai/llm_client.py</td><td>159</td><td>Gemini/OpenAI/Fallback LLM client abstraction with retry logic.</td></tr>
<tr><td class="file-path">analyzer/ai/recommendation_engine.py</td><td>502</td><td>AI + rule-based strategic recommendation generator.</td></tr>
<tr><td class="file-path">analyzer/ai/mitigation_engine.py</td><td>193</td><td>AI + rule-based mitigation and improvement plan generator.</td></tr>
<tr><td class="file-path">analyzer/ai/agent_workflow.py</td><td>395</td><td>LangGraph StateGraph: 5-node agent pipeline with fallback.</td></tr>
<tr><td class="file-path">analyzer/ai/__init__.py</td><td>11</td><td>Public exports for the AI module.</td></tr>
<tr><td class="file-path">analyzer/management/commands/train_ml.py</td><td>67</td><td>Django management command to train ML models.</td></tr>
<tr><td class="file-path">analyzer/management/commands/load_demo_data.py</td><td>427</td><td>Django management command to load 7 demo projects.</td></tr>
</table>

<h3>4.2 All Template Files</h3>
<table>
<tr><th>File</th><th>Purpose</th></tr>
<tr><td class="file-path">templates/base.html</td><td>Master layout: navbar, footer, theme toggle, Bootstrap CDN, Chart.js CDN. All pages extend this.</td></tr>
<tr><td class="file-path">templates/analyzer/dashboard.html</td><td>Stats cards + project table + Chart.js bar chart showing budgets by project.</td></tr>
<tr><td class="file-path">templates/analyzer/project_input.html</td><td>Project creation/editing form + step indicator + market analysis results + competitor cards.</td></tr>
<tr><td class="file-path">templates/analyzer/project_detail.html</td><td>Full project overview with all sections and download PDF button.</td></tr>
<tr><td class="file-path">templates/analyzer/risk_assessment.html</td><td>Radar chart (4 risk dimensions) + score progress bars + SWOT analysis grid + regenerate button.</td></tr>
<tr><td class="file-path">templates/analyzer/recommendations.html</td><td>Recommendation cards grouped by category (Market/Financial/Competitive/Operational) with priority badges.</td></tr>
<tr><td class="file-path">templates/analyzer/ai_analysis.html</td><td>AI analysis display: strategic recommendations, mitigation plan, go/no-go synthesis, confidence level.</td></tr>
<tr><td class="file-path">templates/analyzer/project_pdf.html</td><td>PDF-optimized template with inline CSS, ASCII currency symbols, no external resources.</td></tr>
<tr><td class="file-path">templates/404.html</td><td>Custom 404 error page.</td></tr>
<tr><td class="file-path">templates/500.html</td><td>Custom 500 error page.</td></tr>
</table>

<!-- ==================== PART 5: HOW TO RUN ==================== -->
<div class="page-break"></div>
<h2>PART 5: HOW TO RUN THE PROJECT</h2>

<h3>5.1 Local Development Setup</h3>
<pre>
# 1. Clone the repository
git clone https://github.com/dhonith12/Smart-Failure-Detection.git
cd Smart-Failure-Detection

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run migrations
python manage.py migrate

# 5. Run the server
python manage.py runserver

# 6. Open browser
# http://127.0.0.1:8000
</pre>

<h3>5.2 Training ML Models</h3>
<pre>
python manage.py train_ml --samples 2000
# This generates synthetic data, trains 8 ML models,
# and saves them as .joblib files in analyzer/ml/models/
</pre>

<h3>5.3 Loading Demo Data</h3>
<pre>
python manage.py load_demo_data
# Creates 7 demo projects with full analysis:
# - CloudDeploy (SaaS, low risk)
# - SkillBridge (EdTech, low risk)
# - NeuralAssist Pro (AI/ML, medium risk)
# - PayVault (FinTech, medium risk)
# - GreenLoop (CleanTech, medium risk)
# - MediTrack360 (HealthTech, medium risk)
# - CryptoVault (Blockchain, high risk)
# - ShopSphere (E-Commerce, high risk)
</pre>

<h3>5.4 Configuring AI (Optional)</h3>
<pre>
# Option A: Google Gemini (recommended, free tier)
set GEMINI_API_KEY=your-key-here

# Option B: OpenAI
set OPENAI_API_KEY=sk-...
set OPENAI_MODEL=gpt-4o-mini

# Without any key, the app still works using rule-based engines
</pre>

<h3>5.5 Deploying to Render</h3>
<pre>
# 1. Push to GitHub
git add .
git commit -m "Initial commit"
git push origin main

# 2. Go to render.com -> New -> Blueprint
# 3. Select your repository
# 4. Click Apply
# 5. Render auto-provisions PostgreSQL + web service
# 6. Site goes live at:
#    https://your-app-name.onrender.com
</pre>

<div class="note">
<strong>Key points about deployment:</strong>
<ul>
    <li>render.yaml automatically provisions a free PostgreSQL database</li>
    <li>build.sh runs pip install + collectstatic</li>
    <li>startCommand runs migrations + starts Gunicorn</li>
    <li>Free tier: app sleeps after ~15 min of inactivity (30-60 sec wake-up)</li>
    <li>Free PostgreSQL expires after 30 days</li>
    <li>Every push to main triggers auto-redeploy</li>
</ul>
</div>

<h3>5.6 Project Folder Structure (Final)</h3>
<pre>
DJANGO/
  manage.py                           # Django CLI
  requirements.txt                    # 15 Python dependencies
  render.yaml                         # Render deployment config
  build.sh                            # Build script for Render
  runtime.txt                         # Python version pin
  db.sqlite3                          # Local SQLite database
  smart_failure/                      # Project config
    settings.py                       #   All settings
    urls.py                           #   Root URL routing
    wsgi.py                           #   WSGI entry point
    asgi.py                           #   ASGI entry point
  analyzer/                           # Main app
    models.py                         #   5 database models
    views.py                          #   12 view functions + engines
    forms.py                          #   ProjectForm
    urls.py                           #   9 URL patterns
    admin.py                          #   Admin registration
    apps.py                           #   App config
    tests.py                          #   Test stub
    templatetags/
      currency_filters.py             #   Currency formatting
    ml/                               # Machine Learning
      data_generator.py               #   Synthetic data gen
      market_model.py                 #   TAM/SAM/SOM models
      competitor_model.py             #   Competitor models
      predict.py                      #   3-tier orchestrator
      realtime.py                     #   Live API fetcher
      models/                         #   Saved .joblib files
    ai/                               # AI Strategic Analysis
      __init__.py
      llm_client.py                   #   Gemini/OpenAI clients
      recommendation_engine.py        #   Strategic recs
      mitigation_engine.py            #   Mitigation plan
      agent_workflow.py               #   LangGraph agent
    management/commands/
      train_ml.py                     #   Train ML models
      load_demo_data.py               #   Load demo projects
  templates/
    base.html                         #   Master layout
    404.html, 500.html                #   Error pages
    analyzer/
      dashboard.html                  #   Home page
      project_input.html              #   Create/edit project
      project_detail.html             #   Project details
      risk_assessment.html            #   Risk scores + SWOT
      recommendations.html            #   Action items
      ai_analysis.html                #   AI strategic analysis
      project_pdf.html                #   PDF report template
  static/
    css/style.css                     #   780 lines of custom CSS
    images/                           #   Logo, favicon, screenshots
</pre>

<div class="note" style="margin-top:20px;">
<strong>Congratulations!</strong> You now have a complete understanding of the Smart Failure Detection project. Start with Phase 0 (setup), follow the build order step by step, and you will have a working version of this project. Each phase is designed to be functional on its own - you can see results after completing each phase.
</div>

</body>
</html>
"""


def generate_pdf():
    output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Smart_Failure_Detection_Learning_Guide.pdf')
    with open(output_path, 'wb') as f:
        status = pisa.CreatePDF(HTML_CONTENT, dest=f)
        if status.err:
            print(f"ERROR: PDF generation failed with {status.err} errors")
            return False
    print(f"PDF generated successfully: {output_path}")
    return True


if __name__ == '__main__':
    success = generate_pdf()
    sys.exit(0 if success else 1)
