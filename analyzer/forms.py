from django import forms
from .models import Project


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['name', 'industry', 'business_model', 'currency', 'target_market', 'budget', 'description']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your startup/project name'
            }),
            'industry': forms.Select(attrs={'class': 'form-select'}),
            'business_model': forms.Select(attrs={'class': 'form-select'}),
            'currency': forms.Select(attrs={
                'class': 'form-select border-0 bg-transparent',
                'style': 'width:auto;padding:0 1.5rem 0 0.5rem;cursor:pointer;font-weight:bold',
            }),
            'target_market': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Small businesses in North America'
            }),
            'budget': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., 500000',
                'min': '0'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Describe your project, its goals, and unique value proposition...'
            }),
        }
