from django.contrib import admin
from django.urls import path, include
from home import views
from django.conf.urls.static import static
from django.conf import settings

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('ajax/load-initial-cart/', views.load_initial_cart, name='load_initial_cart'),
    path('signup', views.handleSignup, name='handleSignup'),
    path('login', views.handleLogin, name='handleLogin'),
    path('logout', views.handleLogout, name='handleLogout'),
    path('ajax/remove-item/', views.remove_item, name='remove_item'), # CRITICAL LINE
    # Selling Items
    path('sell_item', views.sell_item, name='sell_item'),
    path('save_item', views.save_item, name='save_item'),
    
    # Tracking & Checkout
    path('track-order/', views.TrackOrder, name='trackorder'),
    path('search', views.search, name='search'),
    path('checkout', views.checkout, name='checkout'),
    path('contact', views.contact, name='contact'),
    
    # AJAX Paths (FIXED LINE BELOW)
    path('ajax/clear-cart/', views.ajax_clear_cart, name='ajax_clear_cart'), 
    path('ajax/add-to-cart/', views.add_to_cart, name='add_to_cart'),
    
    # Extras
    path('loginsignup', views.loginsignup, name='loginsignup'),
    path('generate-receipt/<int:order_id>', views.generate_pdf_receipt, name='generate_receipt'),
    path('product/<int:myid>', views.product_view, name="product_view"),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)