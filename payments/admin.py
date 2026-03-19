from django.contrib import admin
from .models import CreditPack, Transaction


@admin.register(CreditPack)
class CreditPackAdmin(admin.ModelAdmin):
    list_display = ('name', 'credits', 'price', 'is_popular', 'is_active', 'order')
    list_editable = ('is_popular', 'is_active', 'order')


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display  = ('id', 'user', 'type', 'credits', 'amount_htg', 'method', 'status', 'reference', 'created_at')
    list_filter   = ('type', 'status', 'method')
    search_fields = ('user__phone', 'reference')
    ordering      = ('-created_at',)
    readonly_fields = ('created_at',)

    actions = ['approve_transactions']

    def approve_transactions(self, request, queryset):
        for txn in queryset.filter(status='pending', type='purchase'):
            txn.status = 'completed'
            txn.save()
            txn.user.credits += txn.credits
            txn.user.save(update_fields=['credits'])
        self.message_user(request, 'Transactions approuvées et crédits ajoutés.')
    approve_transactions.short_description = "Approuver et créditer"
