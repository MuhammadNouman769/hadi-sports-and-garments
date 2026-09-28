from django.shortcuts import render, get_object_or_404
from .models import Order


def order_invoice(request, order_number):
    """
    Printable receipt (Ctrl+P -> Save as PDF). Kept dependency-free;
    plug in xhtml2pdf/weasyprint later if a real downloadable PDF is needed.
    """
    order = get_object_or_404(Order, order_number=order_number)
    return render(request, 'orders/order_pdf.html', {'order': order})
