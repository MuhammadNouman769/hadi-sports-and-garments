from django.urls import path
from . import views
from .views_invoice import order_invoice

app_name = 'orders'

urlpatterns = [
    path('checkout/', views.checkout, name='checkout'),
    path('success/<str:order_number>/', views.order_success, name='order-success'),
    path('invoice/<str:order_number>/', order_invoice, name='order-invoice'),
]
