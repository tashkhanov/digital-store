from django.contrib import admin
from unfold.admin import ModelAdmin
from unfold.admin import TabularInline
from .models import *

# Register your models here.

# admin.site.register(Category)
# admin.site.register(Brand)

@admin.register(Brand)
class BrandAdmin(ModelAdmin):
    list_display = ('name',)


@admin.register(Category)
class CategoryAdmin(ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}

class ProductCharacteristicInline(TabularInline):
    model = ProductCharacteristic
    extra = 1


@admin.register(Product)
class ProductAdmin(ModelAdmin):
    list_display = ('name', 'price', 'category', 'brand')
    inlines = [ProductCharacteristicInline]
    prepopulated_fields = {
        'slug': ('name',),
        'unique_name': ('name',)
    }


@admin.register(MainBanner)
class MainBannerAdmin(ModelAdmin):
    list_display = ('text', 'image', 'product')


@admin.register(Promotion)
class PromotionAdmin(ModelAdmin):
    list_display = ('image',)

@admin.register(ProfileCustomer)
class ProfileCustomerAdmin(ModelAdmin):
    list_display = ('user', 'image', 'phone')

@admin.register(FavoriteProduct)
class FavoriteProductAdmin(ModelAdmin):
    list_display = ('user', 'product')

@admin.register(Cart)
class CartAdmin(ModelAdmin):
    list_display = ('customer',)

@admin.register(ProductCart)
class ProductCartAdmin(ModelAdmin):
    list_display = ('product', 'quantity', 'cart')

@admin.register(Region)
class RegionAdmin(ModelAdmin):
    list_display = ('name',)

@admin.register(City)
class CityAdmin(ModelAdmin):
    list_display = ('name', 'region')

@admin.register(Delivery)
class DeliveryAdmin(ModelAdmin):
    list_display = ('customer', 'phone', 'region', 'city', 'address')

@admin.register(Order)
class OrderAdmin(ModelAdmin):
    list_display = ('customer', 'cart', 'delivery', 'price', 'completed')

@admin.register(ProductOrder)
class ProductOrderAdmin(ModelAdmin):
    list_display = ('order', 'name', 'slug', 'price', 'photo', 'quantity', 'total_price')


