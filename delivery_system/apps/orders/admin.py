from django.contrib import admin
from .models import Order, OrderPackage

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'status', 'payment_status', 'created_at')
    list_filter = ('status', 'payment_status')
    search_fields = ('user__username',)

@admin.register(OrderPackage)
class OrderPackageAdmin(admin.ModelAdmin):
    list_display = ('order', 'package', 'quantity', 'packaging_quantity')
    search_fields = ('order__id', 'package__name')