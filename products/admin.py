from django.contrib import admin
from products.models import Category, Products, ProductVariant


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name']
    prepopulated_fields = {'slug': ('name',)}


class ProductVariantInline(admin.TabularInline):
    model = ProductVariant
    extra = 1  # Shows 1 empty size row by default; click "Add another" for more


@admin.register(Products)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'gender', 'price', 'total_stock', 'is_active', 'created_at', 'discount_price']
    list_filter = ['category', 'gender', 'is_active', 'created_at']
    list_editable = ['price', 'is_active', 'discount_price', 'category', ]
    search_fields = ['title', 'description']
    prepopulated_fields = {'slug': ('title',)}
    inlines = [ProductVariantInline]
