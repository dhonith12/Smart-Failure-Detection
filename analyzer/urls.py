from django.urls import path
from django.shortcuts import redirect
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('dashboard/', lambda r: redirect('dashboard')),
    path('project-input/', views.project_input, name='project_input'),
    path('project/<int:project_id>/risk/', views.risk_assessment, name='risk_assessment'),
    path('project/<int:project_id>/recommendations/', views.recommendations, name='recommendations'),
    path('project/<int:project_id>/download-pdf/', views.project_pdf, name='project_pdf'),
    path('project/<int:project_id>/', views.project_detail, name='project_detail'),
    path('project/<int:project_id>/delete/', views.project_delete, name='project_delete'),
]
