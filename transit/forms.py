from django import forms
from .models import InfoPanel, Line

class InfoPanelForm(forms.ModelForm):
    class Meta:
        model = InfoPanel
        fields = ['title', 'description', 'info_type', 'priority', 'line', 'start_date', 'end_date']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'start_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'end_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }

class LineForm(forms.ModelForm):
    class Meta:
        model = Line
        fields = ['number', 'name', 'color', 'is_active']
        widgets = {
            'color': forms.TextInput(attrs={'type': 'color'}),
        }