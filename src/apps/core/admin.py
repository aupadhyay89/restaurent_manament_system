from django.contrib import admin

from .models import Bill, MenuItem, Order, OrderItem, Table


class TableAdmin(admin.ModelAdmin):
    list_display = ("table_number", "seating_capacity", "status")
    search_fields = ("table_number",)
    list_filter = ("status",)


class MenuItemAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "is_available")
    search_fields = ("name",)
    list_filter = ("category", "is_available")


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1


class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "table", "status", "total_price", "created_at")
    search_fields = ("id", "table__table_number")
    list_filter = ("status",)
    inlines = [OrderItemInline]


class BillAdmin(admin.ModelAdmin):
    list_display = ("id", "order", "subtotal", "tax_amount", "total", "created_at")
    search_fields = ("id", "order__id")
    list_filter = ("created_at",)


class OrderItemAdmin(admin.ModelAdmin):
    list_display = ("order", "menu_item", "quantity")
    search_fields = ("order__id", "menu_item__name")
    list_filter = ("menu_item",)


admin.site.register(Table, TableAdmin)
admin.site.register(MenuItem, MenuItemAdmin)
admin.site.register(Order, OrderAdmin)
admin.site.register(Bill, BillAdmin)
admin.site.register(OrderItem, OrderItemAdmin)
