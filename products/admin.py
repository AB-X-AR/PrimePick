from django.contrib import admin
from products.models import Category, Products


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Products)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['title', 'price', 'stock', 'created_at']
    list_filter = ['created_at']
    list_editable = ['price']
    search_fields = ['title', 'description']
    prepopulated_fields = {'slug': ('title',)}