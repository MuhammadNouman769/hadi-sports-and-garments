from .models import ProductCategory


def categories_menu(request):
    """
    Powers the header nav:
      - menu_categories: top-level "sport" categories (Cricket, Football, ...) -> Categories mega-menu
      - accessory_categories: top-level "accessory" categories (Bags, Caps, ...) -> Accessories mega-menu
      - footwear_categories: any active category (any level) with "Footwear" in the title -> Footwear dropdown
    """
    base = ProductCategory.objects.filter(is_active=True)

    menu_categories = (
        base.filter(parent__isnull=True, nav_group='sport')
        .prefetch_related('children')
        .order_by('display_order')
    )
    accessory_categories = (
        base.filter(parent__isnull=True, nav_group='accessory')
        .prefetch_related('children')
        .order_by('display_order')
    )
    footwear_categories = (
        base.filter(title__icontains='footwear')
        .order_by('title')
    )

    return {
        'menu_categories': menu_categories,
        'accessory_categories': accessory_categories,
        'footwear_categories': footwear_categories,
    }
