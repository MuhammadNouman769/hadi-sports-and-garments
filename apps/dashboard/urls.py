from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('', views.index, name='index'),

    path('products/', views.product_list, name='product-list'),
    path('products/add/', views.product_edit, name='product-add'),
    path('products/<int:pk>/edit/', views.product_edit, name='product-edit'),
    path('products/<int:pk>/delete/', views.product_delete, name='product-delete'),

    path('categories/', views.category_list, name='category-list'),
    path('categories/add/', views.category_edit, name='category-add'),
    path('categories/<int:pk>/edit/', views.category_edit, name='category-edit'),
    path('categories/<int:pk>/delete/', views.category_delete, name='category-delete'),

    path('orders/', views.order_list, name='order-list'),
    path('orders/<int:pk>/', views.order_detail, name='order-detail'),

    path('customers/', views.customer_list, name='customer-list'),

    path('reviews/', views.review_list, name='review-list'),
    path('reviews/<int:pk>/toggle/', views.review_toggle, name='review-toggle'),
    path('reviews/<int:pk>/delete/', views.review_delete, name='review-delete'),

    path('testimonials/', views.testimonial_list, name='testimonial-list'),
    path('testimonials/add/', views.testimonial_edit, name='testimonial-add'),
    path('testimonials/<int:pk>/edit/', views.testimonial_edit, name='testimonial-edit'),
    path('testimonials/<int:pk>/delete/', views.testimonial_delete, name='testimonial-delete'),

    path('services/', views.service_list, name='service-list'),
    path('services/add/', views.service_edit, name='service-add'),
    path('services/<int:pk>/edit/', views.service_edit, name='service-edit'),
    path('services/<int:pk>/delete/', views.service_delete, name='service-delete'),

    path('faqs/', views.faq_list, name='faq-list'),
    path('faqs/add/', views.faq_edit, name='faq-add'),
    path('faqs/<int:pk>/edit/', views.faq_edit, name='faq-edit'),
    path('faqs/<int:pk>/delete/', views.faq_delete, name='faq-delete'),

    path('messages/', views.message_list, name='message-list'),
    path('settings/', views.site_settings, name='settings'),
]
