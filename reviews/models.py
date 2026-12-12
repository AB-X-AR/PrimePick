from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from products.models import Products
from django.conf import settings
# Create your models here.

class Reviews(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reviews')
    product = models.ForeignKey(Products, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        constraints = [models.UniqueConstraint(fields=['user', 'product'], name='unique_user_product_review')]
    
    def __str__(self):
        return f"Review {self.rating}⭐️ by {self.user.username} for {self.product.name}"



