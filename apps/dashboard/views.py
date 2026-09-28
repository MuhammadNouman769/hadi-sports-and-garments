import json
from datetime import timedelta
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.core.paginator import Paginator
from django.db.models import Sum, Count, Q
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from apps.contact.models import ContactMessage
from apps.main.models import SiteSettings, ServiceSection, FAQ
from apps.orders.models import Order, OrderItem, Customer
from apps.products.models import Product, ProductCategory, Review
from apps.testimonials.models import Testimonial
from .decorators import staff_required
from .forms import (ProductForm, CategoryForm, SiteSettingsForm, ServiceForm,
                    FAQForm, TestimonialForm)


# ---------------- AUTH ----------------
def login_view(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('dashboard:index')
    if request.method == 'POST':
        user = authenticate(request, username=request.POST.get('username'),
                            password=request.POST.get('password'))
        if user and user.is_staff:
            login(request, user)
            return redirect(request.GET.get('next') or 'dashboard:index')
        messages.error(request, 'Invalid credentials or not a staff account.')
    return render(request, 'dashboard/login.html')


def logout_view(request):
    logout(request)
    return redirect('dashboard:login')


# ---------------- HOME ----------------
@staff_required
def index(request):
    valid = Order.objects.exclude(status='cancelled')
    now = timezone.now()

    labels, data = [], []
    for i in range(5, -1, -1):
        y, m = now.year, now.month - i
        while m <= 0:
            m += 12
            y -= 1
        month_start = now.replace(year=y, month=m, day=1, hour=0, minute=0, second=0, microsecond=0)
        ny, nm = (y + 1, 1) if m == 12 else (y, m + 1)
        next_month = month_start.replace(year=ny, month=nm)
        total = valid.filter(created_at__gte=month_start, created_at__lt=next_month) \
            .aggregate(t=Sum('total_amount'))['t'] or 0
        labels.append(month_start.strftime('%b %Y'))
        data.append(float(total))

    top_products = (OrderItem.objects.values('product_title')
                    .annotate(qty=Sum('quantity')).order_by('-qty')[:5])
    status_counts = {s: Order.objects.filter(status=s).count() for s, _ in Order.STATUS_CHOICES}

    context = {
        'total_revenue': valid.aggregate(t=Sum('total_amount'))['t'] or 0,
        'total_orders': Order.objects.count(),
        'pending_orders': Order.objects.filter(status='pending').count(),
        'total_customers': Customer.objects.count(),
        'total_products': Product.objects.count(),
        'low_stock': Product.objects.filter(stock__lte=5).count(),
        'unread_messages': ContactMessage.objects.filter(is_read=False).count(),
        'recent_orders': Order.objects.select_related('customer')[:8],
        'top_products': top_products,
        'chart_labels': json.dumps(labels),
        'chart_data': json.dumps(data),
        'status_labels': json.dumps([s.title() for s in status_counts]),
        'status_data': json.dumps(list(status_counts.values())),
        'active': 'index',
    }
    return render(request, 'dashboard/index.html', context)


# ---------------- GENERIC HELPERS ----------------
def _paginate(request, qs, per=15):
    return Paginator(qs, per).get_page(request.GET.get('page'))


def _edit(request, model, form_class, pk, template, list_name, label, active):
    obj = get_object_or_404(model, pk=pk) if pk else None
    form = form_class(request.POST or None, request.FILES or None, instance=obj)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, f'{label} saved.')
        return redirect(list_name)
    return render(request, template, {'form': form, 'obj': obj, 'label': label, 'active': active,
                                      'back': list_name})


def _delete(request, model, pk, list_name, label):
    obj = get_object_or_404(model, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, f'{label} deleted.')
    return redirect(list_name)


# ---------------- PRODUCTS ----------------
@staff_required
def product_list(request):
    qs = Product.objects.select_related('category')
    q = request.GET.get('q', '').strip()
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(sku__icontains=q))
    return render(request, 'dashboard/product_list.html',
                  {'page_obj': _paginate(request, qs), 'q': q, 'active': 'products'})


@staff_required
def product_edit(request, pk=None):
    return _edit(request, Product, ProductForm, pk, 'dashboard/form.html',
                 'dashboard:product-list', 'Product', 'products')


@staff_required
def product_delete(request, pk):
    return _delete(request, Product, pk, 'dashboard:product-list', 'Product')


# ---------------- CATEGORIES ----------------
@staff_required
def category_list(request):
    qs = ProductCategory.objects.select_related('parent').order_by('parent__title', 'display_order')
    return render(request, 'dashboard/category_list.html',
                  {'page_obj': _paginate(request, qs, 25), 'active': 'categories'})


@staff_required
def category_edit(request, pk=None):
    return _edit(request, ProductCategory, CategoryForm, pk, 'dashboard/form.html',
                 'dashboard:category-list', 'Category', 'categories')


@staff_required
def category_delete(request, pk):
    return _delete(request, ProductCategory, pk, 'dashboard:category-list', 'Category')


# ---------------- ORDERS ----------------
@staff_required
def order_list(request):
    qs = Order.objects.select_related('customer')
    status = request.GET.get('status', '')
    q = request.GET.get('q', '').strip()
    if status:
        qs = qs.filter(status=status)
    if q:
        qs = qs.filter(Q(order_number__icontains=q) | Q(customer__name__icontains=q)
                       | Q(customer__phone__icontains=q))
    return render(request, 'dashboard/order_list.html', {
        'page_obj': _paginate(request, qs), 'status': status, 'q': q,
        'statuses': Order.STATUS_CHOICES, 'active': 'orders'})


@staff_required
def order_detail(request, pk):
    order = get_object_or_404(Order.objects.select_related('customer'), pk=pk)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Order.STATUS_CHOICES):
            order.status = new_status
            order.save(update_fields=['status', 'updated_at'])
            messages.success(request, 'Order status updated.')
        return redirect('dashboard:order-detail', pk=pk)
    return render(request, 'dashboard/order_detail.html', {
        'order': order, 'statuses': Order.STATUS_CHOICES, 'active': 'orders'})


# ---------------- CUSTOMERS ----------------
@staff_required
def customer_list(request):
    qs = Customer.objects.annotate(order_count=Count('orders')).order_by('-created_at')
    q = request.GET.get('q', '').strip()
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(phone__icontains=q) | Q(email__icontains=q))
    return render(request, 'dashboard/customer_list.html',
                  {'page_obj': _paginate(request, qs), 'q': q, 'active': 'customers'})


# ---------------- REVIEWS ----------------
@staff_required
def review_list(request):
    qs = Review.objects.select_related('product')
    return render(request, 'dashboard/review_list.html',
                  {'page_obj': _paginate(request, qs), 'active': 'reviews'})


@staff_required
def review_toggle(request, pk):
    review = get_object_or_404(Review, pk=pk)
    if request.method == 'POST':
        review.is_approved = not review.is_approved
        review.save(update_fields=['is_approved'])
    return redirect('dashboard:review-list')


@staff_required
def review_delete(request, pk):
    return _delete(request, Review, pk, 'dashboard:review-list', 'Review')


# ---------------- TESTIMONIALS ----------------
@staff_required
def testimonial_list(request):
    return render(request, 'dashboard/testimonial_list.html',
                  {'page_obj': _paginate(request, Testimonial.objects.all()), 'active': 'testimonials'})


@staff_required
def testimonial_edit(request, pk=None):
    return _edit(request, Testimonial, TestimonialForm, pk, 'dashboard/form.html',
                 'dashboard:testimonial-list', 'Testimonial', 'testimonials')


@staff_required
def testimonial_delete(request, pk):
    return _delete(request, Testimonial, pk, 'dashboard:testimonial-list', 'Testimonial')


# ---------------- SERVICES ----------------
@staff_required
def service_list(request):
    return render(request, 'dashboard/service_list.html',
                  {'items': ServiceSection.objects.all(), 'active': 'services'})


@staff_required
def service_edit(request, pk=None):
    return _edit(request, ServiceSection, ServiceForm, pk, 'dashboard/form.html',
                 'dashboard:service-list', 'Service', 'services')


@staff_required
def service_delete(request, pk):
    return _delete(request, ServiceSection, pk, 'dashboard:service-list', 'Service')


# ---------------- FAQS ----------------
@staff_required
def faq_list(request):
    return render(request, 'dashboard/faq_list.html', {'items': FAQ.objects.all(), 'active': 'faqs'})


@staff_required
def faq_edit(request, pk=None):
    return _edit(request, FAQ, FAQForm, pk, 'dashboard/form.html', 'dashboard:faq-list', 'FAQ', 'faqs')


@staff_required
def faq_delete(request, pk):
    return _delete(request, FAQ, pk, 'dashboard:faq-list', 'FAQ')


# ---------------- MESSAGES ----------------
@staff_required
def message_list(request):
    if request.method == 'POST':
        ContactMessage.objects.filter(pk=request.POST.get('id')).update(is_read=True)
        return redirect('dashboard:message-list')
    return render(request, 'dashboard/message_list.html',
                  {'page_obj': _paginate(request, ContactMessage.objects.all()), 'active': 'messages'})


# ---------------- SITE SETTINGS (WhatsApp / email etc.) ----------------
@staff_required
def site_settings(request):
    obj = SiteSettings.load()
    form = SiteSettingsForm(request.POST or None, request.FILES or None, instance=obj)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Site settings updated. WhatsApp orders now use the new number.')
        return redirect('dashboard:settings')
    return render(request, 'dashboard/form.html', {
        'form': form, 'obj': obj, 'label': 'Site Settings', 'active': 'settings', 'back': 'dashboard:index'})
