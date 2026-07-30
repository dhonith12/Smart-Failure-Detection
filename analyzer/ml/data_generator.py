import numpy as np
import pandas as pd
import random
import os

INDUSTRIES = [
    'ai_ml', 'fintech', 'healthtech', 'biotech', 'edtech',
    'cybersecurity', 'space_tech', 'agritech', 'insurtech',
    'proptech', 'legaltech', 'martech', 'hrtech',
    'cleantech', 'ecommerce', 'saas', 'iot', 'blockchain',
    'gaming', 'other'
]

BUSINESS_MODELS = [
    'b2b', 'b2c', 'b2b2c', 'd2c', 'marketplace',
    'two_sided', 'subscription', 'freemium', 'usage_based',
    'api_saas', 'advertising', 'revenue_share',
    'white_label', 'franchise', 'aggregator', 'on_demand', 'other'
]

INDUSTRY_CONFIG = {
    'ai_ml': {
        'tam_range': (20_000_000_000, 300_000_000_000),
        'sam_ratio': (0.05, 0.25),
        'som_ratio': (0.01, 0.15),
        'growth_range': (15, 45),
        'competitor_range': (3, 8),
        'avg_funding': (5_000_000, 80_000_000),
        'leader_prob': 0.15,
        'budget_range': (10_000, 2_000_000),
    },
    'fintech': {
        'tam_range': (50_000_000_000, 500_000_000_000),
        'sam_ratio': (0.03, 0.20),
        'som_ratio': (0.005, 0.10),
        'growth_range': (10, 30),
        'competitor_range': (4, 10),
        'avg_funding': (10_000_000, 150_000_000),
        'leader_prob': 0.20,
        'budget_range': (20_000, 3_000_000),
    },
    'healthtech': {
        'tam_range': (30_000_000_000, 250_000_000_000),
        'sam_ratio': (0.04, 0.18),
        'som_ratio': (0.01, 0.12),
        'growth_range': (8, 28),
        'competitor_range': (3, 7),
        'avg_funding': (8_000_000, 100_000_000),
        'leader_prob': 0.18,
        'budget_range': (15_000, 2_500_000),
    },
    'biotech': {
        'tam_range': (10_000_000_000, 150_000_000_000),
        'sam_ratio': (0.03, 0.15),
        'som_ratio': (0.01, 0.10),
        'growth_range': (8, 30),
        'competitor_range': (2, 5),
        'avg_funding': (10_000_000, 200_000_000),
        'leader_prob': 0.18,
        'budget_range': (50_000, 5_000_000),
    },
    'edtech': {
        'tam_range': (5_000_000_000, 100_000_000_000),
        'sam_ratio': (0.05, 0.30),
        'som_ratio': (0.02, 0.20),
        'growth_range': (5, 25),
        'competitor_range': (2, 6),
        'avg_funding': (2_000_000, 40_000_000),
        'leader_prob': 0.12,
        'budget_range': (5_000, 1_000_000),
    },
    'cybersecurity': {
        'tam_range': (10_000_000_000, 200_000_000_000),
        'sam_ratio': (0.04, 0.20),
        'som_ratio': (0.01, 0.12),
        'growth_range': (10, 30),
        'competitor_range': (3, 8),
        'avg_funding': (5_000_000, 60_000_000),
        'leader_prob': 0.20,
        'budget_range': (10_000, 2_000_000),
    },
    'space_tech': {
        'tam_range': (5_000_000_000, 50_000_000_000),
        'sam_ratio': (0.03, 0.15),
        'som_ratio': (0.01, 0.10),
        'growth_range': (15, 40),
        'competitor_range': (2, 5),
        'avg_funding': (10_000_000, 200_000_000),
        'leader_prob': 0.15,
        'budget_range': (50_000, 10_000_000),
    },
    'agritech': {
        'tam_range': (5_000_000_000, 80_000_000_000),
        'sam_ratio': (0.04, 0.20),
        'som_ratio': (0.01, 0.15),
        'growth_range': (8, 25),
        'competitor_range': (2, 6),
        'avg_funding': (2_000_000, 30_000_000),
        'leader_prob': 0.12,
        'budget_range': (5_000, 1_000_000),
    },
    'insurtech': {
        'tam_range': (10_000_000_000, 150_000_000_000),
        'sam_ratio': (0.03, 0.18),
        'som_ratio': (0.01, 0.10),
        'growth_range': (8, 25),
        'competitor_range': (3, 7),
        'avg_funding': (5_000_000, 60_000_000),
        'leader_prob': 0.18,
        'budget_range': (10_000, 2_000_000),
    },
    'proptech': {
        'tam_range': (5_000_000_000, 100_000_000_000),
        'sam_ratio': (0.03, 0.15),
        'som_ratio': (0.01, 0.10),
        'growth_range': (5, 20),
        'competitor_range': (3, 7),
        'avg_funding': (2_000_000, 40_000_000),
        'leader_prob': 0.15,
        'budget_range': (5_000, 1_500_000),
    },
    'legaltech': {
        'tam_range': (3_000_000_000, 50_000_000_000),
        'sam_ratio': (0.04, 0.20),
        'som_ratio': (0.01, 0.15),
        'growth_range': (5, 20),
        'competitor_range': (2, 5),
        'avg_funding': (1_000_000, 20_000_000),
        'leader_prob': 0.12,
        'budget_range': (5_000, 800_000),
    },
    'martech': {
        'tam_range': (10_000_000_000, 150_000_000_000),
        'sam_ratio': (0.04, 0.20),
        'som_ratio': (0.01, 0.12),
        'growth_range': (8, 25),
        'competitor_range': (4, 10),
        'avg_funding': (2_000_000, 40_000_000),
        'leader_prob': 0.22,
        'budget_range': (5_000, 1_500_000),
    },
    'hrtech': {
        'tam_range': (5_000_000_000, 80_000_000_000),
        'sam_ratio': (0.04, 0.20),
        'som_ratio': (0.01, 0.15),
        'growth_range': (5, 20),
        'competitor_range': (3, 7),
        'avg_funding': (2_000_000, 30_000_000),
        'leader_prob': 0.12,
        'budget_range': (5_000, 1_000_000),
    },
    'ecommerce': {
        'tam_range': (10_000_000_000, 200_000_000_000),
        'sam_ratio': (0.03, 0.15),
        'som_ratio': (0.005, 0.08),
        'growth_range': (5, 20),
        'competitor_range': (5, 12),
        'avg_funding': (3_000_000, 60_000_000),
        'leader_prob': 0.25,
        'budget_range': (5_000, 1_500_000),
    },
    'saas': {
        'tam_range': (10_000_000_000, 150_000_000_000),
        'sam_ratio': (0.05, 0.25),
        'som_ratio': (0.01, 0.15),
        'growth_range': (10, 35),
        'competitor_range': (3, 8),
        'avg_funding': (3_000_000, 50_000_000),
        'leader_prob': 0.15,
        'budget_range': (5_000, 1_500_000),
    },
    'iot': {
        'tam_range': (15_000_000_000, 200_000_000_000),
        'sam_ratio': (0.04, 0.20),
        'som_ratio': (0.01, 0.12),
        'growth_range': (8, 30),
        'competitor_range': (3, 7),
        'avg_funding': (5_000_000, 60_000_000),
        'leader_prob': 0.15,
        'budget_range': (10_000, 2_000_000),
    },
    'blockchain': {
        'tam_range': (5_000_000_000, 80_000_000_000),
        'sam_ratio': (0.03, 0.15),
        'som_ratio': (0.005, 0.10),
        'growth_range': (-5, 50),
        'competitor_range': (4, 10),
        'avg_funding': (2_000_000, 40_000_000),
        'leader_prob': 0.20,
        'budget_range': (5_000, 1_000_000),
    },
    'cleantech': {
        'tam_range': (20_000_000_000, 250_000_000_000),
        'sam_ratio': (0.04, 0.20),
        'som_ratio': (0.01, 0.15),
        'growth_range': (8, 30),
        'competitor_range': (3, 7),
        'avg_funding': (5_000_000, 80_000_000),
        'leader_prob': 0.15,
        'budget_range': (10_000, 2_000_000),
    },
    'gaming': {
        'tam_range': (10_000_000_000, 200_000_000_000),
        'sam_ratio': (0.02, 0.15),
        'som_ratio': (0.005, 0.10),
        'growth_range': (5, 25),
        'competitor_range': (4, 10),
        'avg_funding': (1_000_000, 30_000_000),
        'leader_prob': 0.22,
        'budget_range': (3_000, 800_000),
    },
    'other': {
        'tam_range': (5_000_000_000, 100_000_000_000),
        'sam_ratio': (0.05, 0.25),
        'som_ratio': (0.01, 0.15),
        'growth_range': (3, 20),
        'competitor_range': (2, 6),
        'avg_funding': (2_000_000, 30_000_000),
        'leader_prob': 0.12,
        'budget_range': (5_000, 500_000),
    },
}

TARGET_MARKET_SAMPLES = [
    "Small businesses in North America",
    "Enterprise customers globally",
    "Healthcare providers and hospitals",
    "College students aged 18-25",
    "Online retail consumers",
    "IT departments in mid-size companies",
    "Smart home users worldwide",
    "Financial institutions and banks",
    "Remote workers and distributed teams",
    "Environmental organizations",
    "Mobile gamers aged 16-35",
    "Manufacturing companies",
    "K-12 schools and districts",
    "E-commerce sellers on marketplaces",
    "Startups seeking funding",
    "Real estate agents and brokers",
    "Supply chain managers",
    "Content creators and influencers",
    "Rural communities in developing countries",
    "Government agencies",
]

DESCRIPTION_TEMPLATES = [
    "We are building a comprehensive {industry} platform that leverages cutting-edge technology to solve critical problems in the {domain} space. Our solution provides {benefit1} and {benefit2} for {target}.",
    "Our {industry} startup aims to revolutionize how {target} approach {domain}. With our innovative {model} approach, we deliver {benefit1} while reducing costs by 40%.",
    "A next-generation {industry} solution designed for {target}. We combine {benefit1} with {benefit2} to create a seamless experience that drives measurable results.",
    "We provide {industry}-powered tools that help {target} optimize their {domain} operations. Our platform has processed over ₹50Cr in transactions with 99.9% uptime.",
    "Disrupting the {industry} industry with AI-driven {domain} solutions. Our {model} platform serves {target} with {benefit1} and enterprise-grade security.",
]

DOMAIN_MAP = {
    'ai_ml': 'machine learning and data analytics',
    'fintech': 'financial technology and payments',
    'healthtech': 'healthcare delivery and patient management',
    'biotech': 'biotechnology and life sciences',
    'edtech': 'education and learning management',
    'cybersecurity': 'security and threat protection',
    'space_tech': 'space exploration and satellite technology',
    'agritech': 'agriculture and farming technology',
    'insurtech': 'insurance technology and risk management',
    'proptech': 'real estate and property technology',
    'legaltech': 'legal services and compliance',
    'martech': 'marketing automation and analytics',
    'hrtech': 'human resources and talent management',
    'ecommerce': 'online commerce and retail',
    'saas': 'software delivery and enterprise tools',
    'iot': 'connected devices and smart infrastructure',
    'blockchain': 'decentralized applications and digital assets',
    'cleantech': 'sustainability and clean energy',
    'gaming': 'interactive entertainment and game development',
    'other': 'technology and innovation',
}

BENEFITS = [
    "real-time analytics", "AI-powered automation", "seamless integration",
    "cost reduction", "improved efficiency", "enhanced security",
    "scalable infrastructure", "user-friendly interface", "data-driven insights",
    "predictive modeling", "workflow automation", "cloud-native architecture",
]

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


def _generate_target_market(industry):
    samples = TARGET_MARKET_SAMPLES + [
        f"{industry.replace('_', ' ').title()} enthusiasts and professionals",
        f"Businesses operating in the {industry.replace('_', ' ')} sector",
    ]
    return random.choice(samples)


def _generate_description(industry, business_model):
    template = random.choice(DESCRIPTION_TEMPLATES)
    return template.format(
        industry=industry.replace('_', ' '),
        domain=DOMAIN_MAP.get(industry, 'technology'),
        target="businesses and organizations",
        benefit1=random.choice(BENEFITS),
        benefit2=random.choice(BENEFITS),
        model=business_model,
    )


def _generate_trend_data(base_value, growth_rate, years=5):
    current_year = 2026
    trend = {}
    monthly_growth = (1 + growth_rate / 100) ** (1 / 12) - 1
    value = base_value * 0.7 / years
    months = years * 12
    start_month = current_year * 12 - months + 1
    for i in range(months):
        ym = start_month + i
        y = (ym - 1) // 12
        m = (ym - 1) % 12 + 1
        key = f"{y}-{m:02d}"
        noise = np.random.normal(1, 0.05)
        value = value * (1 + monthly_growth) * noise
        trend[key] = max(0, round(value, 2))
    return trend


def generate_dataset(n_samples=2000, seed=42):
    np.random.seed(seed)
    random.seed(seed)

    records = []

    for _ in range(n_samples):
        industry = random.choice(INDUSTRIES)
        business_model = random.choice(BUSINESS_MODELS)
        config = INDUSTRY_CONFIG[industry]

        budget = round(np.random.uniform(*config['budget_range']), 2)
        target_market = _generate_target_market(industry)
        description = _generate_description(industry, business_model)

        tam = round(np.random.uniform(*config['tam_range']), 2)
        sam_ratio = np.random.uniform(*config['sam_ratio'])
        sam = round(tam * sam_ratio, 2)
        som_ratio = np.random.uniform(*config['som_ratio'])
        som = round(sam * som_ratio, 2)

        growth_rate = round(np.random.uniform(*config['growth_range']), 2)

        trend_data = _generate_trend_data(sam * 0.8, growth_rate)

        n_competitors = random.randint(*config['competitor_range'])
        competitors = []
        used_names = set()

        market_shares = np.random.dirichlet(np.ones(n_competitors) * 2)
        market_shares = [round(s * 100, 2) for s in sorted(market_shares, reverse=True)]

        for ci in range(n_competitors):
            name_pool = COMPETITOR_NAMES.get(industry, COMPETITOR_NAMES['other'])
            available = [n for n in name_pool if n not in used_names]
            if not available:
                available = [f"Competitor {ci+1}"]
            name = random.choice(available)
            used_names.add(name)

            if ci == 0 and random.random() < config['leader_prob']:
                position = 'leader'
            elif ci < 2 and random.random() < 0.3:
                position = 'challenger'
            elif random.random() < 0.5:
                position = 'follower'
            else:
                position = 'niche'

            funding = round(np.random.uniform(*config['avg_funding']), 2)
            if position == 'leader':
                funding *= np.random.uniform(1.5, 3.0)
                funding = round(funding, 2)
            elif position == 'challenger':
                funding *= np.random.uniform(1.0, 2.0)
                funding = round(funding, 2)

            founded_year = random.randint(2015, 2025)

            competitors.append({
                'name': name,
                'position': position,
                'market_share': market_shares[ci],
                'funding': funding,
                'founded_year': founded_year,
            })

        record = {
            'industry': industry,
            'business_model': business_model,
            'budget': budget,
            'target_market_length': len(target_market),
            'description_length': len(description),
            'tam': tam,
            'sam': sam,
            'som': som,
            'growth_rate': growth_rate,
            'n_competitors': n_competitors,
            'avg_competitor_funding': round(np.mean([c['funding'] for c in competitors]), 2),
            'leader_count': sum(1 for c in competitors if c['position'] == 'leader'),
            'challenger_count': sum(1 for c in competitors if c['position'] == 'challenger'),
            'total_market_share': round(sum(c['market_share'] for c in competitors), 2),
            'competitor_data': competitors,
            'trend_data': trend_data,
            'target_market': target_market,
            'description': description,
        }

        records.append(record)

    return records


def save_dataset(records, output_dir=None):
    if output_dir is None:
        output_dir = os.path.dirname(os.path.abspath(__file__))

    flat_records = []
    for r in records:
        flat_records.append({
            'industry': r['industry'],
            'business_model': r['business_model'],
            'budget': r['budget'],
            'target_market_length': r['target_market_length'],
            'description_length': r['description_length'],
            'tam': r['tam'],
            'sam': r['sam'],
            'som': r['som'],
            'growth_rate': r['growth_rate'],
            'n_competitors': r['n_competitors'],
            'avg_competitor_funding': r['avg_competitor_funding'],
            'leader_count': r['leader_count'],
            'challenger_count': r['challenger_count'],
            'total_market_share': r['total_market_share'],
        })

    df = pd.DataFrame(flat_records)
    path = os.path.join(output_dir, 'training_data.csv')
    df.to_csv(path, index=False)
    return path


if __name__ == '__main__':
    print("Generating synthetic dataset...")
    records = generate_dataset(n_samples=2000)
    path = save_dataset(records)
    print(f"Saved {len(records)} records to {path}")
