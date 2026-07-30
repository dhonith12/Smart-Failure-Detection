import os
import random
import numpy as np
from decimal import Decimal

COMPETITOR_NAMES = {
    'ai_ml': [
        'DeepMind Solutions', 'NeuralPath AI', 'CogniTech Labs', 'SynapseML',
        'DataForge AI', 'IntelliSense Corp', 'TensorFlow Pro', 'AI Dynamics',
        'MachineLogic Inc', 'PredictiveAI', 'BrainWave Tech', 'AlphaNeural',
    ],
    'fintech': [
        'PayStream', 'VaultEdge', 'FinFlow', 'CoinNexus', 'CreditPulse',
        'WealthBridge', 'LendSmart', 'PayCircle', 'BlockPay', 'InsureTech Pro',
        'TradeWise', 'CashFlow AI',
    ],
    'healthtech': [
        'MediSync', 'HealthPulse', 'CareConnect', 'BioTrack', 'TeleDoc Pro',
        'PatientFirst', 'ClinicEdge', 'PharmaLink', 'HealthAI', 'Wellness360',
        'DiagnosTech', 'MedFlow',
    ],
    'biotech': [
        'GenoMe Labs', 'BioForge', 'CellSync', 'ProteinAI', 'DNATrack',
        'BioPulse', 'SynthoGen', 'ImmunoCore', 'CrisprTech', 'BioVista',
        'NanoMed', 'GeneWise',
    ],
    'edtech': [
        'LearnSmart', 'EduPulse', 'SkillForge', 'ClassConnect', 'StudyHub',
        'TeachMate', 'CourseWave', 'Brainly Pro', 'EduCloud', 'QuizMaster',
        'KnowledgeBase', 'CampusTech',
    ],
    'cybersecurity': [
        'ShieldNet', 'CyberVault', 'ThreatSense', 'SecureGate', 'FireWall AI',
        'DataGuard', 'ZeroTrust Pro', 'SentinelOne', 'CyberPulse', 'VaultSec',
        'IntruDefend', 'CloudShield',
    ],
    'space_tech': [
        'StarLink Systems', 'OrbitalForge', 'CosmoTech', 'AstraLaunch', 'SkyWave',
        'LunarBase', 'SatCom Pro', 'DeepSpace AI', 'RocketPulse', 'OrbitSync',
        'NovaSpace', 'GalaxyTrak',
    ],
    'agritech': [
        'FarmSense', 'AgriPulse', 'CropAI', 'SoilSync', 'HarvestPro',
        'GreenField Tech', 'AgriDrone', 'SeedSmart', 'FarmFlow', 'IrriGrow',
        'YieldPulse', 'EcoFarm',
    ],
    'insurtech': [
        'InsurePulse', 'RiskFlow', 'ClaimAI', 'PolicyHub', 'CoverEdge',
        'LifeBridge', 'UnderwriteAI', 'InsureSync', 'RiskSense', 'PolicyGen',
        'ClaimPulse', 'CoverLink',
    ],
    'proptech': [
        'PropPulse', 'RealtyAI', 'HomeFlow', 'SpaceSync', 'RentHub',
        'PropManager', 'EstateCore', 'LeaseEasy', 'PropView', 'BuildSmart',
        'HomeScout', 'DealFlow',
    ],
    'legaltech': [
        'LexAI', 'CaseFlow', 'ClauseCore', 'LegalPulse', 'DocuGenius',
        'BriefAI', 'ContractSync', 'LawTrack', 'PatentPro', 'LegalEdge',
        'DocketHub', 'ComplyAI',
    ],
    'martech': [
        'MarketPulse', 'AdForge', 'CampaignAI', 'LeadGenius', 'BrandSync',
        'GrowthHack Pro', 'Analytix AI', 'ConvertFlow', 'RetainIQ', 'SocialPulse',
        'AdOptimize', 'SegmentHub',
    ],
    'hrtech': [
        'HRSync', 'TalentAI', 'PeoplePulse', 'HireSmart', 'OnboardFlow',
        'WorkForce Pro', 'CultureAI', 'PayrollHub', 'SkillUp', 'EngageSync',
        'RecruitIQ', 'Perfomance AI',
    ],
    'ecommerce': [
        'ShopFlow', 'CartGenius', 'MarketPulse', 'BuyDirect', 'RetailEdge',
        'EcomAI', 'ShopSmart', 'CartPro', 'MarketLink', 'BuyBetter',
        'RetailSync', 'ShopSphere',
    ],
    'saas': [
        'CloudNine', 'SaaSMetrics', 'AppFlow', 'DevOps Pro', 'DataPipe',
        'TaskMaster', 'WorkflowAI', 'IntegrateHub', 'ScaleUp', 'CloudSync',
        'PipelinePro', 'StackEngine',
    ],
    'iot': [
        'SensorNet', 'ThingConnect', 'DeviceHub', 'SmartLink', 'IoT Pro',
        'ConnectWave', 'MeshNetwork', 'EdgeCompute', 'SenseData', 'AutoConnect',
        'FleetTrack', 'SmartSense',
    ],
    'blockchain': [
        'ChainLink Pro', 'BlockForge', 'CryptoFlow', 'DecentraHub', 'TokenTech',
        'SmartContract Pro', 'LedgerNet', 'Web3 Solutions', 'DeFi Pro', 'BlockStream',
        'ChainGate', 'NodeConnect',
    ],
    'cleantech': [
        'GreenTech', 'EcoFlow', 'SolarEdge', 'CleanPower', 'CarbonZero',
        'EnviroSense', 'WindTech', 'GreenGrid', 'EcoTrack', 'SustainTech',
        'CleanAir Pro', 'PowerGreen',
    ],
    'gaming': [
        'PixelForge', 'GameVault', 'LevelUp Studios', 'PlayTech', 'GamePulse',
        'Vertex Gaming', 'ArcadeX', 'PixelWorks', 'GameForge', 'PlayStack',
        'QuestTech', 'GameSphere',
    ],
    'other': [
        'TechForward', 'InnovateCo', 'NextGen Solutions', 'FutureTech',
        'SwiftScale', 'CoreInnovate', 'BrightPath', 'PeakTech', 'VanguardIO',
        'NexaTech', 'PrimeForge', 'ElevateTech',
    ],
}

POSITION_CHOICES = ['leader', 'challenger', 'follower', 'niche']

STRENGTH_TEMPLATES = [
    "Strong brand recognition in the market",
    "Advanced technology stack with AI capabilities",
    "Large existing user base and network effects",
    "Deep domain expertise and industry knowledge",
    "Strong financial backing and runway",
    "Proprietary data and algorithms",
    "Excellent customer retention rates",
    "First-mover advantage in key segments",
    "Strategic partnerships with major players",
    "Highly skilled engineering team",
]

WEAKNESS_TEMPLATES = [
    "High customer acquisition costs",
    "Limited geographic presence",
    "Dependency on a single revenue stream",
    "Aging technology infrastructure",
    "Slow product development cycle",
    "Limited integration capabilities",
    "Pricing pressure from competitors",
    "Regulatory compliance challenges",
    "Poor mobile experience",
    "Limited customization options",
]


def _extract_features(project):
    return {
        'industry': project.industry,
        'business_model': project.business_model,
        'budget': float(project.budget),
        'target_market_length': len(project.target_market or ''),
        'description_length': len(project.description or ''),
    }


def _features_to_input(features):
    import pandas as pd
    return pd.DataFrame([features])


def predict_market_analysis(project):
    from .realtime import fetch_realtime_market_data

    live = fetch_realtime_market_data(project)
    if live:
        return live

    from .market_model import load_market_models

    features = _extract_features(project)
    models = load_market_models()

    if not models:
        return _fallback_market_analysis(project)

    X = _features_to_input(features)

    tam = max(1000000, float(models['tam'].predict(X)[0]))
    sam = max(100000, float(models['sam'].predict(X)[0]))
    som = max(10000, float(models['som'].predict(X)[0]))
    growth_rate = round(float(models['growth_rate'].predict(X)[0]), 2)

    if sam > tam:
        sam = tam * 0.15
    if som > sam:
        som = sam * 0.10

    trend_data = _generate_trend(sam, growth_rate)

    return {
        'tam': Decimal(str(round(tam, 2))),
        'sam': Decimal(str(round(sam, 2))),
        'som': Decimal(str(round(som, 2))),
        'growth_rate': Decimal(str(growth_rate)),
        'trend_data': trend_data,
    }


def predict_competitors(project):
    from .realtime import fetch_realtime_competitors

    live = fetch_realtime_competitors(project)
    if live:
        return live

    from .competitor_model import load_competitor_models

    features = _extract_features(project)
    models = load_competitor_models()

    if not models:
        return _fallback_competitors(project)

    X = _features_to_input(features)

    n_competitors = max(1, min(12, round(float(models['n_competitors'].predict(X)[0]))))
    avg_funding = max(100000, float(models['avg_competitor_funding'].predict(X)[0]))
    n_leaders = max(0, min(n_competitors, round(float(models['leader_count'].predict(X)[0]))))
    n_challengers = max(0, min(n_competitors - n_leaders, round(float(models['challenger_count'].predict(X)[0]))))

    competitors = _build_competitor_list(
        project.industry, n_competitors, avg_funding, n_leaders, n_challengers
    )

    return competitors


def _build_competitor_list(industry, n, avg_funding, n_leaders, n_challengers):
    name_pool = list(COMPETITOR_NAMES.get(industry, COMPETITOR_NAMES['other']))
    random.shuffle(name_pool)

    competitors = []
    remaining_market = 100.0

    for i in range(n):
        name = name_pool[i % len(name_pool)]
        if i == 0 and i < n_leaders:
            position = 'leader'
            share = round(random.uniform(15, 35), 2)
            funding = round(avg_funding * random.uniform(1.5, 3.0), 2)
        elif i < n_leaders + n_challengers:
            position = 'challenger'
            share = round(random.uniform(8, 20), 2)
            funding = round(avg_funding * random.uniform(1.0, 2.0), 2)
        elif random.random() < 0.4:
            position = 'niche'
            share = round(random.uniform(1, 5), 2)
            funding = round(avg_funding * random.uniform(0.2, 0.6), 2)
        else:
            position = 'follower'
            share = round(random.uniform(3, 12), 2)
            funding = round(avg_funding * random.uniform(0.4, 1.2), 2)

        share = min(share, remaining_market)
        remaining_market -= share

        competitors.append({
            'name': name,
            'position': position,
            'market_share': Decimal(str(share)),
            'funding': Decimal(str(funding)),
            'founded_year': random.randint(2015, 2025),
            'strength': random.choice(STRENGTH_TEMPLATES),
            'weakness': random.choice(WEAKNESS_TEMPLATES),
            'description': f"{name} is a {position} in the {industry.replace('_', ' ')} industry.",
            'website': f"https://www.{name.lower().replace(' ', '').replace('.', '')}.com",
        })

    total_share = sum(float(c['market_share']) for c in competitors)
    if total_share > 100:
        scale = 100.0 / total_share
        for c in competitors:
            c['market_share'] = Decimal(str(round(float(c['market_share']) * scale, 2)))

    return competitors


def _generate_trend(base_value, growth_rate, years=5):
    current_year = 2026
    trend = {}
    monthly_growth = (1 + growth_rate / 100) ** (1 / 12) - 1
    value = float(base_value) * 0.7 / years
    months = years * 12
    start_month = current_year * 12 - months + 1
    for i in range(months):
        ym = start_month + i
        y = (ym - 1) // 12
        m = (ym - 1) % 12 + 1
        key = f"{y}-{m:02d}"
        noise = np.random.normal(1, 0.03)
        value = value * (1 + monthly_growth) * noise
        trend[key] = max(0, round(value, 2))
    return trend


def _fallback_market_analysis(project):
    budget = float(project.budget)
    industry_tam_multiplier = {
        'ai_ml': 500, 'fintech': 800, 'healthtech': 400, 'biotech': 600,
        'edtech': 150, 'cybersecurity': 350, 'space_tech': 800, 'agritech': 200,
        'insurtech': 400, 'proptech': 250, 'legaltech': 150, 'martech': 200,
        'hrtech': 150, 'ecommerce': 300, 'saas': 250, 'iot': 350,
        'blockchain': 120, 'cleantech': 400, 'gaming': 200, 'other': 150,
    }
    mult = industry_tam_multiplier.get(project.industry, 200)
    tam = budget * mult * random.uniform(0.8, 1.5)
    sam = tam * random.uniform(0.05, 0.20)
    som = sam * random.uniform(0.02, 0.15)
    growth = random.uniform(5, 25)

    return {
        'tam': Decimal(str(round(tam, 2))),
        'sam': Decimal(str(round(sam, 2))),
        'som': Decimal(str(round(som, 2))),
        'growth_rate': Decimal(str(round(growth, 2))),
        'trend_data': _generate_trend(sam, growth),
    }


def _fallback_competitors(project):
    n = random.randint(3, 6)
    return _build_competitor_list(
        project.industry, n, random.uniform(1_000_000, 10_000_000),
        random.randint(0, 1), random.randint(0, 2)
    )
