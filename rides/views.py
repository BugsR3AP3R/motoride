from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.http import JsonResponse
from django.contrib import messages
from django.views.decorators.http import require_POST
import json
from .models import RideOffer, RideRating
from .forms import RideOfferForm, RateForm
from accounts.models import User


@login_required
def new_offer(request):
    """Client creates a new ride offer."""
    user = request.user
    if user.role != User.ROLE_CLIENT:
        return redirect('driver_dashboard')

    if user.credits < 1:
        messages.warning(request, 'Vous n\'avez plus de crédits. Rechargez votre compte.')
        return redirect('buy_credits')

    form = RideOfferForm()

    if request.method == 'POST':
        form = RideOfferForm(request.POST)
        if form.is_valid():
            offer = form.save(commit=False)
            offer.client = user
            offer.save()
            messages.success(request, 'Votre offre de course a été publiée ! Les chauffeurs disponibles vont la recevoir.')
            return redirect('track_ride', pk=offer.pk)

    # ✅ AJOUT ICI
    price_suggestions = [100,150,200,250,300,400,500,750]

    return render(request, 'client/new_offer.html', {
        'form': form,
        'price_suggestions': price_suggestions
    })



@login_required
def track_ride(request, pk):
    """Client tracks an active ride."""
    offer = get_object_or_404(RideOffer, pk=pk, client=request.user)
    return render(request, 'client/track_ride.html', {'offer': offer})


@login_required
def ride_history(request):
    user  = request.user
    rides = RideOffer.objects.filter(
        **({'client': user} if user.role == User.ROLE_CLIENT else {'driver': user})
    ).order_by('-created_at')
    return render(request, 'shared/ride_history.html', {'rides': rides, 'page': 'history'})


@login_required
def offer_detail(request, pk):
    """Driver views an offer and can accept/counter."""
    offer = get_object_or_404(RideOffer, pk=pk, status=RideOffer.STATUS_PENDING)

    counter_prices = [150, 200, 250, 300, 400, 500]

    return render(request, 'driver/offer_detail.html', {
        'offer': offer,
        'counter_prices': counter_prices
    })



@login_required
@require_POST
def accept_offer(request, pk):
    offer = get_object_or_404(RideOffer, pk=pk, status=RideOffer.STATUS_PENDING)
    user  = request.user
    if user.role != User.ROLE_DRIVER:
        return JsonResponse({'error': 'Accès interdit'}, status=403)
    if user.credits < 1:
        messages.warning(request, 'Vous n\'avez plus de crédits.')
        return redirect('driver_dashboard')

    offer.driver      = user
    offer.status      = RideOffer.STATUS_ACCEPTED
    offer.final_price = offer.proposed_price
    offer.accepted_at = timezone.now()
    offer.save()
    # Debit 1 credit from driver
    user.credits = max(0, user.credits - 1)
    user.save(update_fields=['credits'])
    messages.success(request, f'Vous avez accepté la course de {offer.client.display_name} !')
    return redirect('active_ride', pk=offer.pk)


@login_required
@require_POST
def counter_offer(request, pk):
    offer = get_object_or_404(RideOffer, pk=pk, status=RideOffer.STATUS_PENDING)
    try:
        data  = json.loads(request.body)
        price = int(data.get('price', 0))
    except (json.JSONDecodeError, ValueError):
        price = int(request.POST.get('price', 0))

    if price < 50:
        return JsonResponse({'error': 'Prix minimum 50 HTG'}, status=400)

    offer.driver        = request.user
    offer.counter_price = price
    offer.status        = RideOffer.STATUS_NEGOTIATING
    offer.save()
    return JsonResponse({'success': True, 'counter_price': price})


@login_required
@require_POST
def client_accept_counter(request, pk):
    offer = get_object_or_404(RideOffer, pk=pk, client=request.user, status=RideOffer.STATUS_NEGOTIATING)
    offer.final_price = offer.counter_price
    offer.status      = RideOffer.STATUS_ACCEPTED
    offer.accepted_at = timezone.now()
    offer.save()
    # Debit 1 credit from client
    request.user.credits = max(0, request.user.credits - 1)
    request.user.save(update_fields=['credits'])
    return JsonResponse({'success': True})


@login_required
@require_POST
def start_ride(request, pk):
    offer = get_object_or_404(RideOffer, pk=pk, driver=request.user)
    offer.status     = RideOffer.STATUS_IN_PROGRESS
    offer.started_at = timezone.now()
    offer.save()
    return JsonResponse({'success': True})


@login_required
@require_POST
def complete_ride(request, pk):
    offer = get_object_or_404(RideOffer, pk=pk)
    offer.status       = RideOffer.STATUS_COMPLETED
    offer.completed_at = timezone.now()
    offer.save()
    # Increment total_rides for both
    offer.client.total_rides += 1
    offer.client.save(update_fields=['total_rides'])
    if offer.driver:
        offer.driver.total_rides += 1
        offer.driver.save(update_fields=['total_rides'])
        # Re-enable driver availability
        dp = getattr(offer.driver, 'driver_profile', None)
        if dp:
            dp.is_available = True
            dp.save(update_fields=['is_available'])
    return JsonResponse({'success': True, 'ride_id': offer.pk})


@login_required
@require_POST
def cancel_ride(request, pk):
    offer = get_object_or_404(RideOffer, pk=pk)
    if request.user not in [offer.client, offer.driver]:
        return JsonResponse({'error': 'Interdit'}, status=403)
    if not offer.is_active():
        return JsonResponse({'error': 'Course non annulable'}, status=400)
    offer.status = RideOffer.STATUS_CANCELLED
    offer.save()
    # Refund credit if pending
    if offer.status == RideOffer.STATUS_PENDING:
        offer.client.credits += 1
        offer.client.save(update_fields=['credits'])
    return JsonResponse({'success': True})


@login_required
def active_ride(request, pk):
    offer = get_object_or_404(RideOffer, pk=pk)
    return render(request, 'driver/active_ride.html', {'offer': offer})


@login_required
def rate_ride(request, pk):
    offer = get_object_or_404(RideOffer, pk=pk, status=RideOffer.STATUS_COMPLETED)
    user  = request.user
    already_rated = RideRating.objects.filter(ride=offer, from_user=user).exists()
    if already_rated:
        messages.info(request, 'Vous avez déjà évalué cette course.')
        return redirect('ride_history')

    if request.method == 'POST':
        form = RateForm(request.POST)
        if form.is_valid():
            to_user = offer.driver if user.role == User.ROLE_CLIENT else offer.client
            RideRating.objects.create(
                ride=offer, from_user=user, to_user=to_user,
                score=form.cleaned_data['score'],
                comment=form.cleaned_data.get('comment', ''),
            )
            messages.success(request, 'Merci pour votre évaluation !')
            return redirect('ride_history')
    else:
        form = RateForm()

    to_name = offer.driver.display_name if user.role == User.ROLE_CLIENT else offer.client.display_name
    return render(request, 'shared/rate_ride.html', {'form': form, 'offer': offer, 'to_name': to_name})


@login_required
def nearby_drivers_api(request):
    """Returns JSON list of available drivers near coords."""
    lat  = float(request.GET.get('lat', 18.5944))
    lng  = float(request.GET.get('lng', -72.3074))
    vtype = request.GET.get('type', '')

    from accounts.models import DriverProfile
    import math

    drivers_qs = DriverProfile.objects.filter(
        is_available=True,
        current_lat__isnull=False,
        current_lng__isnull=False,
    ).select_related('user')
    if vtype in ['moto', 'car']:
        drivers_qs = drivers_qs.filter(vehicle_type=vtype)

    def haversine(lat1, lng1, lat2, lng2):
        R = 6371
        dlat = math.radians(lat2 - lat1)
        dlng = math.radians(lng2 - lng1)
        a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlng/2)**2
        return R * 2 * math.asin(math.sqrt(a))

    data = []
    for dp in drivers_qs:
        dist = haversine(lat, lng, dp.current_lat, dp.current_lng)
        if dist <= 10:  # 10km radius
            data.append({
                'id':           dp.user_id,
                'name':         dp.user.display_name,
                'vehicle_type': dp.vehicle_type,
                'lat':          dp.current_lat,
                'lng':          dp.current_lng,
                'rating':       dp.user.rating,
                'is_verified':  dp.user.is_verified,
                'dist_km':      round(dist, 1),
                'eta_min':      max(1, int(dist / 0.4)),  # ~24km/h avg city
            })

    data.sort(key=lambda x: x['dist_km'])
    return JsonResponse({'drivers': data[:20]})


@login_required
@require_POST
def toggle_availability(request):
    dp = getattr(request.user, 'driver_profile', None)
    if not dp:
        return JsonResponse({'error': 'Profil chauffeur introuvable'}, status=404)
    dp.is_available = not dp.is_available
    dp.save(update_fields=['is_available'])
    return JsonResponse({'available': dp.is_available})


@login_required
@require_POST
def update_location(request):
    dp = getattr(request.user, 'driver_profile', None)
    if not dp:
        return JsonResponse({'error': 'Profil chauffeur introuvable'}, status=404)
    try:
        data = json.loads(request.body)
        dp.current_lat = data['lat']
        dp.current_lng = data['lng']
        dp.save(update_fields=['current_lat', 'current_lng'])
    except (json.JSONDecodeError, KeyError):
        return JsonResponse({'error': 'Données invalides'}, status=400)
    return JsonResponse({'success': True})
