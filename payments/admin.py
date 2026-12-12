from django.contrib import admin
from payments.models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['order_id', 'transaction_id', 'amount', 'created_at']
    list_filter = ['created_at']
    search_fields = ['order__order_number', 'transaction_id']