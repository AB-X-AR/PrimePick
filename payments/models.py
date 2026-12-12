from django.db.models.constants import OnConflict
from django.db import models
from orders.models import Order
# Create your models here.

class Payment(models.Model):
    PAYMENT_METHOD_CHOICES = [
        ('UPI', 'Upi'),
        ('CARD', 'Credit/Debit Card'),
        ('NETBANKING', 'Netbanking'),
        ('COD', 'Cash On Delivery'),
    ]
    PAYMENT_STATUS = [
        ('PENDING', 'Pending'),
        ('SUCCESS', 'Success'),
        ('FAILED', 'Failed'),
        ('REFUNDED', 'Refunded'),
    ]
    order_id = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='payment')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES)
    transaction_id = models.CharField(max_length=100, unique=True, blank=True, null=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=15, choices=PAYMENT_STATUS, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Payment {self.id or self.transaction_id} - {self.status}"
