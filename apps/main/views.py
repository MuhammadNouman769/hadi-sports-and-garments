from django.shortcuts import render
from django.db.models import Avg, Count

from apps.products.models import Product, ProductCategory
from apps.testimonials.models import Testimonial
from .models import ServiceSection, FAQ


def home(request):
    featured_products = (
        Product.objects.filter(is_active=True, is_featured=True)
        .select_related('category')[:8]
    )
    if featured_products.count() < 4:
        featured_products = Product.objects.filter(is_active=True).select_related('category')[:8]

    new_arrivals = Product.objects.filter(is_active=True).order_by('-created_at')[:8]

    top_categories = ProductCategory.objects.filter(parent__isnull=True, is_active=True).order_by('display_order')[:8]

    testimonials = Testimonial.objects.filter(is_active=True).order_by('-created_at')[:6]

    services = ServiceSection.objects.filter(is_active=True)[:4]

    context = {
        'featured_products': featured_products,
        'new_arrivals': new_arrivals,
        'top_categories': top_categories,
        'testimonials': testimonials,
        'services': services,
    }
    return render(request, 'pages/index.html', context)


def about(request):
    return render(request, 'pages/about.html')


def services(request):
    service_sections = ServiceSection.objects.filter(is_active=True)
    return render(request, 'pages/services.html', {'service_sections': service_sections})


def faqs(request):
    faq_list = FAQ.objects.filter(is_active=True)
    return render(request, 'pages/faqs.html', {'faq_list': faq_list})


def privacy_policy(request):
    return render(request, 'pages/privacy-policy.html')


def terms_of_use(request):
    return render(request, 'pages/terms-of-use.html')


def sitemap_view(request):
    categories = ProductCategory.objects.filter(parent__isnull=True, is_active=True)
    return render(request, 'pages/sitemap.html', {'categories': categories})


def error_404(request, exception=None):
    return render(request, '404.html', status=404)


def error_500(request):
    return render(request, '500.html', status=500)
