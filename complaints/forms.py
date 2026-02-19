from django import forms
from .models import Complaint


class ComplaintForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ['title', 'category']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control form-control-lg',
                'placeholder': 'Kratki opis problema...'
            }),
            'category': forms.Select(attrs={
                'class': 'form-select form-select-lg'
            }),
        }
