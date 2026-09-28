from .models import ProductCategory


def categories_menu(request):
    """
    Exposes {{ menu_categories }} in every template: top-level categories with
    their sub_categories prefetched, used to build the header mega-menu.
    """
    categories = (
        ProductCategory.objects.filter(parent__isnull=True, is_active=True)
        .prefetch_related('children')
        .order_by('display_order')
    )
    return {'menu_categories': categories}
