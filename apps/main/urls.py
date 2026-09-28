from django.urls import path
from . import views

app_name = 'main'

urlpatterns = [
    path('', views.home, name='home-view'),
    path('about/', views.about, name='about'),
    path('services/', views.services, name='services'),
    path('faqs/', views.faqs, name='faqs'),
    path('privacy-policy/', views.privacy_policy, name='privacy-policy'),
    path('terms-of-use/', views.terms_of_use, name='terms-of-use'),
    path('sitemap/', views.sitemap_view, name='sitemap'),
]
