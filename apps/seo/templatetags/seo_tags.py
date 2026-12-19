"""JSON-LD structured data (schema.org) built in Python so quotes/HTML are always escaped."""
import json
import re

from django import template
from django.utils.html import strip_tags
from django.utils.safestring import mark_safe

from apps.seo.utils import abs_url, site_url

register = template.Library()


def _dump(data):
    # '<' escaped so the JSON can never close the <script> tag.
    payload = json.dumps(data, ensure_ascii=False, indent=None).replace('<', '\\u003c')
    return mark_safe(f'<script type="application/ld+json">{payload}</script>')


def _clean(text, limit=300):
    text = re.sub(r'\s+', ' ', strip_tags(text or '')).strip()
    return text if len(text) <= limit else text[:limit - 1].rsplit(' ', 1)[0] + '…'


def _file_url(f):
    try:
        return abs_url(f.url) if f else ''
    except Exception:
        return ''


@register.simple_tag
def org_jsonld(site):
    """Store + WebSite schema, shown on every page."""
    base = site_url()
    name = getattr(site, 'site_name', '') or 'Hadi Sports'
    logo = _file_url(getattr(site, 'logo', None)) or abs_url('/static/images/logo.png')
    same_as = [getattr(site, k, '') for k in ('facebook_url', 'instagram_url', 'tiktok_url', 'youtube_url')]
    store = {
        '@type': 'SportingGoodsStore',
        '@id': base + '/#organization',
        'name': name,
        'url': base + '/',
        'logo': logo,
        'image': _file_url(getattr(site, 'banner_image', None)) or logo,
        'description': _clean(getattr(site, 'about_text', ''), 300),
        'email': getattr(site, 'contact_email', ''),
        'telephone': getattr(site, 'contact_phone', ''),
        'address': {
            '@type': 'PostalAddress',
            'streetAddress': getattr(site, 'address', ''),
            'addressCountry': 'PK',
        },
        'sameAs': [u for u in same_as if u],
        'priceRange': 'Rs',
    }
    store = {k: v for k, v in store.items() if v not in ('', [], None)}
    website = {
        '@type': 'WebSite',
        '@id': base + '/#website',
        'url': base + '/',
        'name': name,
        'publisher': {'@id': base + '/#organization'},
        'potentialAction': {
            '@type': 'SearchAction',
            'target': {'@type': 'EntryPoint', 'urlTemplate': base + '/products/?q={search_term_string}'},
            'query-input': 'required name=search_term_string',
        },
    }
    return _dump({'@context': 'https://schema.org', '@graph': [store, website]})


@register.simple_tag
def product_jsonld(product, reviews=None):
    base = site_url()
    images = [abs_url(u) for u in product.gallery_images]
    in_stock = product.stock > 0
    data = {
        '@context': 'https://schema.org',
        '@type': 'Product',
        'name': product.title,
        'image': images,
        'description': _clean(product.short_description or product.description or product.title, 300),
        'sku': product.sku,
        'brand': {'@type': 'Brand', 'name': product.brand or 'Hadi Sports'},
        'offers': {
            '@type': 'Offer',
            'url': abs_url(product.get_absolute_url()),
            'priceCurrency': 'PKR',
            'price': f'{product.final_price:.2f}',
            'itemCondition': 'https://schema.org/NewCondition',
            'availability': 'https://schema.org/InStock' if in_stock else 'https://schema.org/OutOfStock',
            'seller': {'@id': base + '/#organization'},
        },
    }
    if product.category:
        data['category'] = product.category.title
    count = product.review_count
    if count:
        data['aggregateRating'] = {
            '@type': 'AggregateRating',
            'ratingValue': str(product.average_rating),
            'reviewCount': str(count),
            'bestRating': '5',
            'worstRating': '1',
        }
        if reviews is not None:
            data['review'] = [{
                '@type': 'Review',
                'author': {'@type': 'Person', 'name': r.customer_name},
                'datePublished': r.created_at.date().isoformat(),
                'reviewRating': {'@type': 'Rating', 'ratingValue': str(r.rating), 'bestRating': '5'},
                'reviewBody': _clean(r.comment, 400),
            } for r in list(reviews)[:5]]
    return _dump(data)


@register.simple_tag
def breadcrumb_jsonld(*pairs):
    """Usage: {% breadcrumb_jsonld 'Home' '/' 'Shop' '/products/' %}  (name, path, name, path ...)"""
    items = []
    for i in range(0, len(pairs) - 1, 2):
        items.append({
            '@type': 'ListItem',
            'position': len(items) + 1,
            'name': pairs[i],
            'item': abs_url(pairs[i + 1]),
        })
    return _dump({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': items})


@register.simple_tag
def faq_jsonld(faqs):
    entities = [{
        '@type': 'Question',
        'name': f.question,
        'acceptedAnswer': {'@type': 'Answer', 'text': _clean(f.answer, 1000)},
    } for f in faqs]
    if not entities:
        return ''
    return _dump({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': entities})


@register.simple_tag
def meta_text(text, limit=155):
    """Plain-text, length-limited string for meta descriptions."""
    return _clean(text, limit)
