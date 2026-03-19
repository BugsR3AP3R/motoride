# views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.utils.crypto import get_random_string
import json
from .models import CreditPack, Transaction


DEFAULT_PACKS = [
    {'name': 'Starter',  'credits': 5,  'price': 250,  'is_popular': False, 'order': 1},
    {'name': 'Standard', 'credits': 10, 'price': 450,  'is_popular': True,  'order': 2},
    {'name': 'Premium',  'credits': 20, 'price': 800,  'is_popular': False, 'order': 3},
    {'name': 'Pro',      'credits': 50, 'price': 1750, 'is_popular': False, 'order': 4},
]


@login_required
def buy_credits(request):
    packs = CreditPack.objects.filter(is_active=True)
    if not packs.exists():
        # Seed default packs
        for p in DEFAULT_PACKS:
            CreditPack.objects.get_or_create(name=p['name'], defaults=p)
        packs = CreditPack.objects.filter(is_active=True)

    transactions = Transaction.objects.filter(user=request.user, type='purchase').order_by('-created_at')[:5]
    context = {'packs': packs, 'transactions': transactions, 'page': 'credits'}
    return render(request, 'shared/buy_credits.html', context)


@login_required
@require_POST
def initiate_payment(request):
    try:
        data   = json.loads(request.body)
        pack   = get_object_or_404(CreditPack, pk=data['pack_id'], is_active=True)
        method = data.get('method', 'moncash')
        phone  = data.get('phone', '')
    except (json.JSONDecodeError, KeyError):
        return JsonResponse({'error': 'Données invalides'}, status=400)

    # Create pending transaction
    ref = get_random_string(12).upper()
    txn = Transaction.objects.create(
        user=request.user,
        pack=pack,
        type=Transaction.TYPE_PURCHASE,
        credits=pack.credits,
        amount_htg=pack.price,
        method=method,
        phone=phone,
        status=Transaction.STATUS_PENDING,
        reference=ref,
    )

    instructions = {
        'moncash': f'Envoyez {pack.price} HTG au numéro MonCash +509 3XXX-XXXX avec la référence {ref}. Vos crédits seront activés sous 15 minutes.',
        'natcash': f'Envoyez {pack.price} HTG au numéro NatCash +509 4XXX-XXXX avec la référence {ref}. Vos crédits seront activés sous 15 minutes.',
        'deposit': f'Effectuez un dépôt de {pack.price} HTG dans un point partenaire MotoRide et envoyez le reçu avec la référence {ref} au +509 XXXX-XXXX.',
    }

    return JsonResponse({
        'success': True,
        'transaction_id': txn.pk,
        'reference': ref,
        'instructions': instructions.get(method, ''),
        'pack_name': pack.name,
        'credits': pack.credits,
        'amount': pack.price,
    })


@login_required
def confirm_payment(request, txn_id):
    """Admin-triggered or webhook-triggered confirmation."""
    txn = get_object_or_404(Transaction, pk=txn_id, user=request.user, status=Transaction.STATUS_PENDING)
    txn.status = Transaction.STATUS_COMPLETED
    txn.save()
    # Credit user
    request.user.credits += txn.credits
    request.user.save(update_fields=['credits'])
    messages.success(request, f'{txn.credits} crédits ont été ajoutés à votre compte !')
    return redirect('buy_credits')


@login_required
def transaction_history(request):
    txns = Transaction.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'shared/transactions.html', {'transactions': txns, 'page': 'credits'})


def balance_api(request):
    from django.contrib.auth.decorators import login_required
    from django.http import JsonResponse
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Non authentifié'}, status=401)
    return JsonResponse({'credits': request.user.credits})
