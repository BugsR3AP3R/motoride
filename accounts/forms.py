from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import User, DriverProfile


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label='Numéro de téléphone',
        widget=forms.TextInput(attrs={'placeholder': '+509 XXXX XXXX', 'class': 'form-control form-control-lg'})
    )
    password = forms.CharField(
        label='Mot de passe',
        widget=forms.PasswordInput(attrs={'placeholder': '••••••••', 'class': 'form-control form-control-lg'})
    )


class ClientRegisterForm(forms.ModelForm):
    password1 = forms.CharField(label='Mot de passe', widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    password2 = forms.CharField(label='Confirmer',    widget=forms.PasswordInput(attrs={'class': 'form-control'}))

    class Meta:
        model  = User
        fields = ['first_name', 'last_name', 'phone']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Jean'}),
            'last_name':  forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Pierre'}),
            'phone':      forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+509 XXXX XXXX'}),
        }

    def clean_phone(self):
        phone = self.cleaned_data['phone']
        if User.objects.filter(phone=phone).exists():
            raise forms.ValidationError('Ce numéro est déjà utilisé.')
        return phone

    def clean(self):
        cleaned = super().clean()
        if cleaned.get('password1') != cleaned.get('password2'):
            raise forms.ValidationError('Les mots de passe ne correspondent pas.')
        return cleaned

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.ROLE_CLIENT
        user.set_password(self.cleaned_data['password1'])
        if commit:
            user.save()
        return user


class DriverRegisterForm(ClientRegisterForm):
    vehicle_type  = forms.ChoiceField(
        choices=DriverProfile.VEHICLE_CHOICES, label='Type de véhicule',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    vehicle_model = forms.CharField(label='Modèle', widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Honda CB150'}))
    vehicle_plate = forms.CharField(label='Plaque', widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'AB-1234'}))
    license_number= forms.CharField(label='N° Licence', widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'LIC-XXXXXX'}))

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.ROLE_DRIVER
        if commit:
            user.save()
            DriverProfile.objects.create(
                user           = user,
                vehicle_type   = self.cleaned_data['vehicle_type'],
                vehicle_model  = self.cleaned_data['vehicle_model'],
                vehicle_plate  = self.cleaned_data['vehicle_plate'],
                license_number = self.cleaned_data['license_number'],
            )
        return user


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model  = User
        fields = ['first_name', 'last_name', 'avatar', 'id_card']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name':  forms.TextInput(attrs={'class': 'form-control'}),
        }


class DriverProfileUpdateForm(forms.ModelForm):
    class Meta:
        model  = DriverProfile
        fields = ['vehicle_type', 'vehicle_model', 'vehicle_plate', 'vehicle_photo', 'license_number', 'license_photo']
        widgets = {
            'vehicle_type':  forms.Select(attrs={'class': 'form-select'}),
            'vehicle_model': forms.TextInput(attrs={'class': 'form-control'}),
            'vehicle_plate': forms.TextInput(attrs={'class': 'form-control'}),
            'license_number':forms.TextInput(attrs={'class': 'form-control'}),
        }
