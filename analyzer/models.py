from django.db import models
import json


class Project(models.Model):
    CURRENCY_CHOICES = [
        ('INR', '₹ INR - Indian Rupee'),
        ('USD', '$ USD - US Dollar'),
        ('EUR', '€ EUR - Euro'),
        ('GBP', '£ GBP - British Pound'),
        ('JPY', '¥ JPY - Japanese Yen'),
        ('AUD', 'A$ AUD - Australian Dollar'),
        ('CAD', 'C$ CAD - Canadian Dollar'),
        ('SGD', 'S$ SGD - Singapore Dollar'),
        ('AED', 'د.إ AED - UAE Dirham'),
    ]

    INDUSTRY_CHOICES = [
        ('ai_ml', 'AI & Machine Learning'),
        ('fintech', 'FinTech'),
        ('healthtech', 'HealthTech'),
        ('biotech', 'BioTech'),
        ('edtech', 'EdTech'),
        ('cybersecurity', 'Cybersecurity'),
        ('space_tech', 'Space Tech'),
        ('agritech', 'AgriTech'),
        ('insurtech', 'InsurTech'),
        ('proptech', 'PropTech'),
        ('legaltech', 'LegalTech'),
        ('martech', 'MarTech'),
        ('hrtech', 'HR Tech'),
        ('cleantech', 'CleanTech / Climate Tech'),
        ('ecommerce', 'E-Commerce'),
        ('saas', 'SaaS'),
        ('iot', 'IoT'),
        ('blockchain', 'Blockchain / Web3'),
        ('gaming', 'Gaming'),
        ('other', 'Other'),
    ]

    BUSINESS_MODEL_CHOICES = [
        ('b2b', 'B2B'),
        ('b2c', 'B2C'),
        ('b2b2c', 'B2B2C'),
        ('d2c', 'Direct to Consumer'),
        ('marketplace', 'Marketplace'),
        ('two_sided', 'Two-Sided Platform'),
        ('subscription', 'Subscription'),
        ('freemium', 'Freemium'),
        ('usage_based', 'Usage-Based / Pay-as-You-Go'),
        ('api_saas', 'API-as-a-Service'),
        ('advertising', 'Advertising'),
        ('revenue_share', 'Revenue Share'),
        ('white_label', 'White Label / Licensing'),
        ('franchise', 'Franchise'),
        ('aggregator', 'Aggregator'),
        ('on_demand', 'On-Demand'),
        ('other', 'Other'),
    ]

    name = models.CharField(max_length=200)
    industry = models.CharField(max_length=50, choices=INDUSTRY_CHOICES)
    business_model = models.CharField(max_length=50, choices=BUSINESS_MODEL_CHOICES)
    currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES, default='INR')
    target_market = models.CharField(max_length=300)
    budget = models.DecimalField(max_digits=15, decimal_places=2)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    def get_currency_symbol(self):
        symbols = {
            'INR': '₹', 'USD': '$', 'EUR': '€', 'GBP': '£',
            'JPY': '¥', 'AUD': 'A$', 'CAD': 'C$', 'SGD': 'S$', 'AED': 'د.إ',
        }
        return symbols.get(self.currency, '₹')

    def get_risk_score(self):
        return getattr(self, 'riskassessment', None)

    def get_market_analysis(self):
        return getattr(self, 'marketanalysis', None)

    def get_competitors(self):
        return self.competitors.all()


class MarketAnalysis(models.Model):
    project = models.OneToOneField(Project, on_delete=models.CASCADE, related_name='marketanalysis')
    tam = models.DecimalField(max_digits=15, decimal_places=2, help_text="Total Addressable Market (INR)")
    sam = models.DecimalField(max_digits=15, decimal_places=2, help_text="Serviceable Addressable Market (INR)")
    som = models.DecimalField(max_digits=15, decimal_places=2, help_text="Serviceable Obtainable Market (INR)")
    trend_data = models.JSONField(default=dict, help_text="Year-wise market trend data as JSON")
    growth_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Annual growth rate %")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Market Analysis for {self.project.name}"

    def get_trend_years(self):
        return list(self.trend_data.keys()) if self.trend_data else []

    def get_trend_values(self):
        return list(self.trend_data.values()) if self.trend_data else []


class Competitor(models.Model):
    COMPETITIVE_POSITION_CHOICES = [
        ('leader', 'Market Leader'),
        ('challenger', 'Challenger'),
        ('follower', 'Follower'),
        ('niche', 'Niche Player'),
    ]

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='competitors')
    name = models.CharField(max_length=200)
    website = models.URLField(blank=True, null=True)
    description = models.TextField(blank=True)
    market_share = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Estimated market share %")
    strength = models.TextField(blank=True, help_text="Key strengths")
    weakness = models.TextField(blank=True, help_text="Key weaknesses")
    position = models.CharField(max_length=50, choices=COMPETITIVE_POSITION_CHOICES, default='follower')
    funding = models.DecimalField(max_digits=15, decimal_places=2, default=0, help_text="Total funding in INR")
    founded_year = models.IntegerField(default=2020)

    class Meta:
        ordering = ['-market_share']

    def __str__(self):
        return f"{self.name} ({self.project.name})"


class RiskAssessment(models.Model):
    RISK_LEVEL_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]

    project = models.OneToOneField(Project, on_delete=models.CASCADE, related_name='riskassessment')
    overall_score = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Overall risk score 0-100")
    market_risk = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    financial_risk = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    competitive_risk = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    operational_risk = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    risk_level = models.CharField(max_length=20, choices=RISK_LEVEL_CHOICES, default='medium')
    recommendations = models.JSONField(default=list)
    swot = models.JSONField(default=dict, help_text="SWOT analysis as JSON {strengths, weaknesses, opportunities, threats}")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Risk Assessment for {self.project.name}"


class AIRecommendation(models.Model):
    SOURCE_CHOICES = [
        ('ai', 'AI Generated'),
        ('rule_based', 'Rule-Based Engine'),
        ('hybrid', 'Hybrid (AI + Rules)'),
    ]

    STATUS_CHOICES = [
        ('generated', 'Generated'),
        ('reviewed', 'Reviewed'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    ]

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='ai_recommendations')
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default='ai')
    provider = models.CharField(max_length=50, default='', help_text="LLM provider used (Gemini, OpenAI, etc.)")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='generated')
    phase = models.CharField(max_length=30, default='recommendation', help_text="Analysis phase (recommendation, mitigation, synthesis)")

    strategic_recommendations = models.JSONField(default=list, help_text="AI-generated strategic recommendations")
    mitigation_plan = models.JSONField(default=dict, help_text="AI-generated mitigation and improvement plan")
    synthesis = models.JSONField(default=dict, help_text="Synthesized analysis output (go/no-go, priorities, etc.)")
    risk_analysis = models.JSONField(default=dict, help_text="AI risk analysis insights")
    executive_summary = models.TextField(blank=True, default='', help_text="Executive summary of the AI analysis")

    confidence_level = models.CharField(max_length=20, default='medium', help_text="AI confidence level")
    processing_time_ms = models.IntegerField(default=0, help_text="Time taken for AI analysis in milliseconds")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"AI Recommendations for {self.project.name} ({self.source})"

    def get_go_no_go(self):
        if self.synthesis:
            return self.synthesis.get('go_no_go_recommendation', 'Pending')
        return 'Pending'

    def get_top_priorities(self):
        if self.synthesis:
            return self.synthesis.get('top_3_priorities', [])
        return []

    def get_recommendations_count(self):
        return len(self.strategic_recommendations.get('recommendations', [])) if self.strategic_recommendations else 0

    def get_mitigations_count(self):
        return len(self.mitigation_plan.get('mitigations', [])) if self.mitigation_plan else 0
