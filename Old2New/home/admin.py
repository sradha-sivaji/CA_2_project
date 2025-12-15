import json
from django.contrib import admin
from .models import Item, Order, TrackUpdate

# 1. Better Item Management (Search & Filter Items)
class ItemAdmin(admin.ModelAdmin):
    list_display = ('item_id', 'name', 'category', 'price', 'sellername')
    search_fields = ('name', 'brand', 'category')
    list_filter = ('category', 'condition')

# 2. Better Order Management (See Order Details Clearly)
class OrderAdmin(admin.ModelAdmin):
    # CHANGE: Replaced 'items_json' with 'order_items_list' in this list
    list_display = ('order_id', 'name', 'order_items_list', 'email', 'state', 'phone')
    search_fields = ('order_id', 'name', 'email', 'zip_code')
    readonly_fields = ('order_items_list',)

    # NEW FUNCTION: Paste this inside the class
    def order_items_list(self, obj):
        try:
            # FIX: Import ast to handle single quotes safely
            import ast
            cart = ast.literal_eval(obj.items_json)
            
            if not cart: return "Empty"
            
            # Fetch items from DB
            products = Item.objects.filter(item_id__in=[int(k) for k in cart.keys()])
            
            # Format nicely
            return ", ".join([f"{p.name} (x{cart.get(str(p.item_id))})" for p in products])
        except Exception as e:
            # This will print the actual error if something else goes wrong
            return f"Error: {e}"
    
    order_items_list.short_description = "Items Ordered"

# 3. PRO TRACKING SYSTEM (Edit Status without opening pages)
class TrackUpdateAdmin(admin.ModelAdmin):
    # Columns to show in the list
    list_display = ('order', 'update', 'daysleft', 'timestamp')
    
    # Enable Fast Editing (Click and type directly in the list)
    list_editable = ('update', 'daysleft')
    
    # Search by Order ID or Update Text
    search_fields = ('order__order_id', 'update')
    
    # Filter sidebar by date
    list_filter = ('timestamp',)

# Register the models
admin.site.register(Item, ItemAdmin)
admin.site.register(Order, OrderAdmin)
admin.site.register(TrackUpdate, TrackUpdateAdmin)