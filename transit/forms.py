from django import forms
from .models import InfoPanel

class InfoPanelForm(forms.ModelForm):
    class Meta:
        model = InfoPanel
        fields = ['title', 'description', 'info_type', 'priority', 'line', 'start_date', 'end_date']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'start_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'end_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }