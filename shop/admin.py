from django.contrib import admin
from .models import Store, Product, Order, OrderItem, Review, PasswordResetToken


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    inlines = [OrderItemInline]
    list_display = ("id", "buyer", "email", "created_at")


admin.site.register(Store)
admin.site.register(Product)
admin.site.register(Review)
admin.site.register(PasswordResetToken)
