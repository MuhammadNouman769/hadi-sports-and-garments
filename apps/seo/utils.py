"""Shared SEO helpers: absolute URLs and the list of public, indexable pages."""
from django.conf import settings
from django.db.models import Max
from django.urls import reverse


def site_url():
    return settings.SITE_URL.rstrip('/')


def abs_url(path_or_url):
    """Turn '/media/x.png' into 'https://domain/media/x.png'. Full URLs pass through."""
    if not path_or_url:
        return ''
    if str(path_or_url).startswith(('http://', 'https://')):
        return str(path_or_url)
    return site_url() + '/' + str(path_or_url).lstrip('/')


def _image_url(image_field):
    try:
        return abs_url(image_field.url) if image_field else ''
    except Exception:
        return ''


def get_public_urls():
    """
    Every page that should appear in sitemap.xml / sitemap.txt.
    Returns a list of dicts: loc, lastmod (date or None), changefreq, priority, images (list).
    Cart, checkout, orders, dashboard and search/sort URLs are deliberately left out.
    """
    from apps.products.models import Product, ProductCategory

    entries = []

    static_pages = [
        ('main:home-view', 'daily', '1.0'),
        ('products:product-list', 'daily', '0.9'),
        ('main:services', 'monthly', '0.7'),
        ('main:about', 'monthly', '0.6'),
        ('main:faqs', 'monthly', '0.6'),
        ('contact:contact', 'monthly', '0.6'),
        ('main:sitemap', 'monthly', '0.3'),
        ('main:privacy-policy', 'yearly', '0.2'),
        ('main:terms-of-use', 'yearly', '0.2'),
    ]
    for name, freq, prio in static_pages:
        entries.append({
            'loc': abs_url(reverse(name)), 'lastmod': None,
            'changefreq': freq, 'priority': prio, 'images': [],
        })

    # Categories: only those that actually list products (empty category pages are thin
    # content and waste crawl budget). A parent counts if any of its sub-categories has products.
    # lastmod = newest product inside (the category model has no updated_at).
    cat_lastmod = {}
    parent_of = dict(ProductCategory.objects.values_list('id', 'parent_id'))
    for cat_id, newest in (
        Product.objects.filter(is_active=True, category__isnull=False)
        .values_list('category_id').annotate(m=Max('updated_at'))
    ):
        for cid in (cat_id, parent_of.get(cat_id)):
            if cid and (cid not in cat_lastmod or newest > cat_lastmod[cid]):
                cat_lastmod[cid] = newest
    for cat in ProductCategory.objects.filter(is_active=True, id__in=cat_lastmod.keys()):
        entries.append({
            'loc': abs_url(cat.get_absolute_url()),
            'lastmod': cat_lastmod[cat.id].date(),
            'changefreq': 'weekly',
            'priority': '0.8' if cat.parent_id is None else '0.7',
            'images': [],
        })

    for p in Product.objects.filter(is_active=True).order_by('-updated_at'):
        images = [u for u in (_image_url(p.image), _image_url(p.image_2), _image_url(p.image_3)) if u]
        entries.append({
            'loc': abs_url(p.get_absolute_url()),
            'lastmod': p.updated_at.date(),
            'changefreq': 'weekly',
            'priority': '0.8',
            'images': images,
            'image_title': p.title,
        })
    return entries
