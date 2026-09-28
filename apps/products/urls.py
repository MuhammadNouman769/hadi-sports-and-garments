from django.urls import path
from apps.main import views as main_views
from . import views

app_name = 'products'

urlpatterns = [
    # Alias kept for compatibility with templates that reverse the homepage
    # via {% url 'products:home-view' %} (as in the original services.html).
    path('', main_views.home, name='home-view'),

    path('products/', views.product_list, name='product-list'),
    path('category/<slug:slug>/', views.product_list, name='category-detail'),
    path('product/<slug:slug>/', views.product_detail, name='product-detail'),
]
