# models.py
from django.db import models
from django.conf import settings


class CreditPack(models.Model):
    name     = models.CharField(max_length=50)
    credits  = models.PositiveIntegerField()
    price    = models.PositiveIntegerField()  # HTG
    is_popular = models.BooleanField(default=False)
    is_active  = models.BooleanField(default=True)
    order    = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.name} — {self.credits} crédits / {self.price} HTG"


class Transaction(models.Model):
    METHOD_MONCASH = 'moncash'
    METHOD_NATCASH = 'natcash'
    METHOD_DEPOSIT = 'deposit'
    METHOD_CHOICES = [
        (METHOD_MONCASH, 'MonCash'),
        (METHOD_NATCASH, 'NatCash'),
        (METHOD_DEPOSIT, 'Dépôt physique'),
    ]

    TYPE_PURCHASE = 'purchase'
    TYPE_DEBIT    = 'debit'
    TYPE_REFUND   = 'refund'
    TYPE_CHOICES  = [(TYPE_PURCHASE, 'Achat'), (TYPE_DEBIT, 'Débit'), (TYPE_REFUND, 'Remboursement')]

    STATUS_PENDING   = 'pending'
    STATUS_COMPLETED = 'completed'
    STATUS_FAILED    = 'failed'
    STATUS_CHOICES   = [(STATUS_PENDING, 'En attente'), (STATUS_COMPLETED, 'Complété'), (STATUS_FAILED, 'Échoué')]

    user       = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='transactions')
    pack       = models.ForeignKey(CreditPack, on_delete=models.SET_NULL, null=True, blank=True)
    type       = models.CharField(max_length=10, choices=TYPE_CHOICES)
    credits    = models.IntegerField()  # can be negative for debits
    amount_htg = models.PositiveIntegerField(default=0)
    method     = models.CharField(max_length=10, choices=METHOD_CHOICES, blank=True)
    phone      = models.CharField(max_length=20, blank=True)
    status     = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_PENDING)
    reference  = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Transaction #{self.pk} — {self.user.display_name} — {self.credits} crédits"
