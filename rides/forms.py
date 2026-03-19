# forms.py
from django import forms
from .models import RideOffer


PRICE_CHOICES = [100, 150, 200, 250, 300, 400, 500, 750, 1000]


class RideOfferForm(forms.ModelForm):
    class Meta:
        model  = RideOffer
        fields = [
            'pickup_address', 'pickup_lat', 'pickup_lng',
            'dest_address', 'dest_lat', 'dest_lng',
            'proposed_price', 'vehicle_type', 'schedule', 'scheduled_at',
        ]
        widgets = {
            'pickup_address': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Votre position de départ', 'id': 'pickup_address'}),
            'dest_address':   forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Votre destination', 'id': 'dest_address'}),
            'pickup_lat':     forms.HiddenInput(attrs={'id': 'pickup_lat'}),
            'pickup_lng':     forms.HiddenInput(attrs={'id': 'pickup_lng'}),
            'dest_lat':       forms.HiddenInput(attrs={'id': 'dest_lat'}),
            'dest_lng':       forms.HiddenInput(attrs={'id': 'dest_lng'}),
            'proposed_price': forms.NumberInput(attrs={'class': 'form-control form-control-lg', 'placeholder': 'Ex: 250', 'min': 50}),
            'vehicle_type':   forms.Select(attrs={'class': 'form-select'}),
            'schedule':       forms.Select(attrs={'class': 'form-select', 'id': 'schedule_select'}),
            'scheduled_at':   forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local', 'id': 'scheduled_at'}),
        }


class RateForm(forms.Form):
    score   = forms.IntegerField(min_value=1, max_value=5, widget=forms.HiddenInput(attrs={'id': 'score_input'}))
    comment = forms.CharField(required=False, widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Commentaire optionnel…'}))
