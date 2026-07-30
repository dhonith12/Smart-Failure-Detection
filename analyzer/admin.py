from django.contrib import admin
from .models import Project, MarketAnalysis, Competitor, RiskAssessment


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'industry', 'business_model', 'budget', 'created_at']
    list_filter = ['industry', 'business_model']
    search_fields = ['name', 'description']


@admin.register(MarketAnalysis)
class MarketAnalysisAdmin(admin.ModelAdmin):
    list_display = ['project', 'tam', 'sam', 'som', 'growth_rate']
    search_fields = ['project__name']


@admin.register(Competitor)
class CompetitorAdmin(admin.ModelAdmin):
    list_display = ['name', 'project', 'position', 'market_share', 'funding']
    list_filter = ['position', 'project']
    search_fields = ['name']


@admin.register(RiskAssessment)
class RiskAssessmentAdmin(admin.ModelAdmin):
    list_display = ['project', 'overall_score', 'risk_level', 'market_risk', 'financial_risk', 'competitive_risk', 'operational_risk']
    list_filter = ['risk_level']
    search_fields = ['project__name']
