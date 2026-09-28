from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q

from .models import Product, ProductCategory, Review


def product_list(request, slug=None):
    products = Product.objects.filter(is_active=True).select_related('category')
    current_category = None

    if slug:
        current_category = get_object_or_404(ProductCategory, slug=slug, is_active=True)
        category_ids = [current_category.id] + list(
            current_category.children.filter(is_active=True).values_list('id', flat=True)
        )
        # If it's a sub-category itself, just filter by its own id too
        category_ids.append(current_category.id)
        products = products.filter(category_id__in=category_ids)

    query = request.GET.get('q', '').strip()
    if query:
        products = products.filter(
            Q(title__icontains=query) | Q(description__icontains=query) | Q(brand__icontains=query)
        )

    sort = request.GET.get('sort', 'newest')
    sort_map = {
        'newest': '-created_at',
        'price_low': 'price',
        'price_high': '-price',
        'name': 'title',
    }
    products = products.order_by(sort_map.get(sort, '-created_at'))

    paginator = Paginator(products, 12)
    page_obj = paginator.get_page(request.GET.get('page'))

    all_categories = ProductCategory.objects.filter(parent__isnull=True, is_active=True).order_by('display_order')

    context = {
        'page_obj': page_obj,
        'products': page_obj.object_list,
        'current_category': current_category,
        'all_categories': all_categories,
        'query': query,
        'sort': sort,
    }
    return render(request, 'products/product_list.html', context)


def product_detail(request, slug):
    product = get_object_or_404(Product.objects.select_related('category'), slug=slug, is_active=True)
    reviews = product.reviews.filter(is_approved=True)
    related_products = Product.objects.filter(
        category=product.category, is_active=True
    ).exclude(id=product.id)[:4]

    if request.method == 'POST':
        name = request.POST.get('customer_name', '').strip()
        rating = request.POST.get('rating')
        comment = request.POST.get('comment', '').strip()
        if name and rating and comment:
            Review.objects.create(
                product=product,
                customer_name=name,
                customer_email=request.POST.get('customer_email', '').strip(),
                rating=int(rating),
                comment=comment,
            )
            messages.success(request, 'Thank you! Your review has been submitted.')
            return redirect('products:product-detail', slug=slug)
        messages.error(request, 'Please fill in your name, rating and comment.')

    context = {
        'product': product,
        'reviews': reviews,
        'related_products': related_products,
    }
    return render(request, 'products/product_detail.html', context)
