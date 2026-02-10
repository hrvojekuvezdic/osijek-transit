from django import forms
from .models import Delay

class DelayForm(forms.ModelForm):
    class Meta:
        model = Delay
        fields = ['line', 'station', 'delay_type', 'delay_minutes', 'description', 'estimated_resolution_time']
        widgets = {
            'line': forms.Select(attrs={'class': 'form-select'}),
            'station': forms.Select(attrs={'class': 'form-select'}),
            'delay_type': forms.Select(attrs={'class': 'form-select'}),
            'delay_minutes': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'estimated_resolution_time': forms.DateTimeInput(
                attrs={'class': 'form-control', 'type': 'datetime-local'},
                format='%Y-%m-%dT%H:%M'
            ),
        }
        labels = {
            'line': 'Linija',
            'station': 'Stanica',
            'delay_type': 'Vrsta kašnjenja',
            'delay_minutes': 'Kašnjenje (minute)',
            'description': 'Opis',
            'estimated_resolution_time': 'Procijenjeno vrijeme rješavanja',
        }
        help_texts = {
            'station': 'Opcionalno - odaberi stanicu ako je relevantno',
            'estimated_resolution_time': 'Opcionalno - kada očekuješ da će problem biti riješen',
        }
