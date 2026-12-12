from django.contrib import admin
from accounts.models import CustomerProfile
# Register your models here.


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'phone', 'city', 'state', 'created_at']
    ordering = ['id']  # 1, 2, 3... from top to bottom (use ['-id'] for newest first)
    search_fields = ['user__username', 'user__email', 'phone', 'city']
