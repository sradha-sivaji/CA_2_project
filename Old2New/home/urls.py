from django.contrib import admin
from django.urls import path, include
from . import views
from django.conf.urls.static import static
from django.conf import settings

urlpatterns = [
    path('', views.home, name='home'),
    path('signup', views.handleSignup, name='handleSignup'),
    path('login', views.handleLogin, name='handleLogin'),
    path('logout', views.handleLogout, name='handleLogout'),
    
    # Updated paths for Clothing Store
    path('sell-item', views.sell_item, name='sell_item'),
    path('save_item', views.save_item, name='save_item'),
    
    path('loginsignup', views.loginsignup, name='loginsignup'),
    path('track-order/', views.TrackOrder, name='trackorder'),
    path('search', views.search, name='search'),
    path('checkout', views.checkout, name='checkout'),
    path('contact', views.contact, name='contact'),
    
    # AJAX Cart Logic
    path('ajax/clear-cart/', views.ajax_clear_cart, name='ajax_clear_cart'),
    path('ajax/add-to-cart/', views.add_to_cart, name='add_to_cart'),
    path('ajax/increment-cart/', views.increment_cart, name='increment_cart'),
    path('ajax/decrement-cart/', views.decrement_cart, name='decrement_cart'),
    
    # ... your paths ...
    path('generate-receipt/<int:order_id>', views.generate_pdf_receipt, name='generate_receipt'),
    path('product/<int:myid>', views.product_view, name="product_view"),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT) + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)