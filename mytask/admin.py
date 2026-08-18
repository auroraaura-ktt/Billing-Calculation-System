from django.contrib import admin
from .models import Customer, Bill, BillItem


class BillItemInline(admin.TabularInline):
    """Inline editing of bill items within a bill."""
    model = BillItem
    extra = 1


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['name', 'phone', 'email', 'created_at']
    search_fields = ['name', 'phone', 'email']


@admin.register(Bill)
class BillAdmin(admin.ModelAdmin):
    list_display = ['bill_number', 'customer', 'date', 'status', 'total', 'item_count']
    list_filter = ['status', 'date']
    search_fields = ['bill_number', 'customer__name']
    inlines = [BillItemInline]
    readonly_fields = ['bill_number', 'subtotal', 'tax_amount', 'total', 'item_count']


@admin.register(BillItem)
class BillItemAdmin(admin.ModelAdmin):
    list_display = ['bill', 'description', 'quantity', 'unit_price', 'line_total']
    search_fields = ['description', 'bill__bill_number']