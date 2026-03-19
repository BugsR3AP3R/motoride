from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.generic import View
from .forms import LoginForm, ClientRegisterForm, DriverRegisterForm, ProfileUpdateForm, DriverProfileUpdateForm
from .models import User


def landing(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'accounts/landing.html')


class LoginView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('dashboard')
        return render(request, 'accounts/login.html', {'form': LoginForm()})

    def post(self, request):
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect(request.GET.get('next', 'dashboard'))
        return render(request, 'accounts/login.html', {'form': form})


class RegisterView(View):
    def get(self, request):
        role = request.GET.get('role', 'client')
        Form = DriverRegisterForm if role == 'driver' else ClientRegisterForm
        return render(request, 'accounts/register.html', {'form': Form(), 'role': role})

    def post(self, request):
        role = request.POST.get('role', 'client')
        Form = DriverRegisterForm if role == 'driver' else ClientRegisterForm
        form = Form(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Bienvenue {user.first_name} ! Votre compte a été créé avec succès. Vous avez 5 crédits pour commencer.')
            return redirect('dashboard')
        return render(request, 'accounts/register.html', {'form': form, 'role': role})


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard(request):
    user = request.user
    if user.role == User.ROLE_DRIVER:
        return redirect('driver_dashboard')
    return redirect('client_dashboard')


@login_required
def client_dashboard(request):
    from rides.models import RideOffer
    active_ride = RideOffer.objects.filter(
        client=request.user,
        status__in=['pending', 'negotiating', 'accepted', 'driver_en_route', 'in_progress']
    ).first()
    recent_rides = RideOffer.objects.filter(client=request.user, status='completed').order_by('-created_at')[:5]
    context = {
        'active_ride': active_ride,
        'recent_rides': recent_rides,
        'page': 'home',
    }
    return render(request, 'client/dashboard.html', context)


@login_required
def driver_dashboard(request):
    from rides.models import RideOffer
    import json
    active_ride = RideOffer.objects.filter(
        driver=request.user,
        status__in=['accepted', 'driver_en_route', 'in_progress']
    ).first()
    pending_offers = RideOffer.objects.filter(status='pending').select_related('client').order_by('-created_at')[:20]
    context = {
        'active_ride': active_ride,
        'pending_offers': pending_offers,
        'driver_profile': getattr(request.user, 'driver_profile', None),
        'page': 'home',
    }
    return render(request, 'driver/dashboard.html', context)


@login_required
def profile(request):
    user = request.user
    profile_form = ProfileUpdateForm(instance=user)
    driver_form  = None
    if user.role == User.ROLE_DRIVER:
        dp = getattr(user, 'driver_profile', None)
        driver_form = DriverProfileUpdateForm(instance=dp) if dp else DriverProfileUpdateForm()

    if request.method == 'POST':
        profile_form = ProfileUpdateForm(request.POST, request.FILES, instance=user)
        if profile_form.is_valid():
            u = profile_form.save()
            if user.role == User.ROLE_DRIVER:
                dp = getattr(user, 'driver_profile', None)
                driver_form = DriverProfileUpdateForm(request.POST, request.FILES, instance=dp)
                if driver_form.is_valid():
                    driver_form.save()
            u.check_verification()
            messages.success(request, 'Profil mis à jour avec succès !')
            return redirect('profile')

    context = {
        'profile_form': profile_form,
        'driver_form':  driver_form,
        'page': 'profile',
    }
    return render(request, 'accounts/profile.html', context)
