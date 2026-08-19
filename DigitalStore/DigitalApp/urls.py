from django.contrib import admin
from django.urls import path
from .views import *

urlpatterns = [
    path('', home, name='index'),
    path('product/<slug:slug>/', ProductDetail.as_view(), name='detail'),
    path('category/<slug:slug>/', ProductByCategory.as_view(), name='category'),
    path('profile/', profile_customer_view, name='profile'),
    path('profile/edit/', change_profile_view, name='change_profile'),
    path('my_favorite/', favorite_view, name='favorite'),
    path('action_favorite/<slug:slug>/', save_favorite_product, name='action_fav'),
    path('search/', SearchListView.as_view(), name='search'),
    path('login/', login_view, name='login'),
    path('register/', register_view, name='register'),
    path('logout/', logout_view, name='logout'),
    path('my_cart/', my_cart_view, name='my_cart'),
    path('action_cart/<slug:slug>/<str:action>/', add_or_delete_view, name='add_or_delete'),
    path('cart/clear/', clear_cart_view, name='clear_cart'),
    path('checkout/', checkout_view, name='checkout'),
    path('create-checkout-session/', create_checkout_session, name='create_checkout_session'),
    path('success/', success_payment, name='success'),
]