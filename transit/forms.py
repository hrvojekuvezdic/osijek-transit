from django import forms
from .models import InfoPanel, Line, Station, LineStation, Schedule, Vehicle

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

class StationForm(forms.ModelForm):
    class Meta:
        model = Station
        fields = ['name', 'address', 'latitude', 'longitude']
        widgets = {
            'latitude': forms.NumberInput(attrs={'step': '0.000001'}),
            'longitude': forms.NumberInput(attrs={'step': '0.000001'}),
        }

class AddStationToLineForm(forms.Form):
    name = forms.CharField(max_length=100, label='Naziv')
    address = forms.CharField(max_length=200, label='Adresa (kvart)')
    latitude = forms.DecimalField(max_digits=9, decimal_places=6, widget=forms.NumberInput(attrs={'step': '0.000001'}), label='Širina')
    longitude = forms.DecimalField(max_digits=9, decimal_places=6, widget=forms.NumberInput(attrs={'step': '0.000001'}), label='Visina')

    direction = forms.ChoiceField(choices=LineStation.Direction.choices, label='Smjer')
    order = forms.IntegerField(min_value=1, label='Poredak')

class RegenerateScheduleForm(forms.Form):
    line = forms.ModelChoiceField(
        queryset=Line.objects.none(),
        label='Linija',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    direction = forms.ChoiceField(
        choices=LineStation.Direction.choices,
        label='Smjer',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    day_type = forms.ChoiceField(
        choices=Schedule.DAY_TYPE_CHOICES,
        label='Tip dana',
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    def __init__(self, *args, station=None, **kwargs):
        super().__init__(*args, **kwargs)
        if station:
            line_ids = LineStation.objects.filter(
                station=station
            ).values_list('line_id', flat=True).distinct()
            self.fields['line'].queryset = Line.objects.filter(id__in=line_ids)

class AssignVehicleForm(forms.Form):
    vehicle = forms.ModelChoiceField(
        queryset=Vehicle.objects.none(),
        label='Odaberi vozilo',
        empty_label='-- Odaberi vozilo --',
        widget=forms.Select(attrs={'class': 'form-select form-select-lg'})
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['vehicle'].queryset = Vehicle.objects.filter(
            driver=None,
            status__in=['ACTIVE', 'INACTIVE']
        ).select_related('line').order_by('line__number')

class VehicleForm(forms.ModelForm):
    class Meta:
        model = Vehicle
        fields = ['vehicle_id', 'line', 'status', 'current_direction']
        widgets = {
            'vehicle_id': forms.TextInput(attrs={
                'class': 'form-control form-control-lg',
                'placeholder': 'npr. T-101'
            }),
            'line': forms.Select(attrs={'class': 'form-select form-select-lg'}),
            'status': forms.Select(attrs={'class': 'form-select form-select-lg'}),
            'current_direction': forms.Select(attrs={'class': 'form-select form-select-lg'}),
        }
