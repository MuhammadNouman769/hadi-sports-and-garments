from django.conf import settings

from .utils import abs_url, site_url


def seo(request):
    """Canonical URL, robots directive and verification tags for every public template."""
    base = site_url()
    canonical = base + request.path

    # Only real pagination is kept in the canonical; q/sort/etc. collapse to the clean URL.
    page = request.GET.get('page', '')
    if page.isdigit() and int(page) > 1:
        canonical += f'?page={int(page)}'

    # Search-result and sort variants are duplicates: let Google follow links but not index them.
    robots = 'index, follow, max-image-preview:large, max-snippet:-1'
    if request.GET.get('q') or request.GET.get('sort'):
        robots = 'noindex, follow'

    site = None
    try:
        from apps.main.models import SiteSettings
        site = SiteSettings.load()
    except Exception:
        pass

    og_image = ''
    if site is not None:
        for field in (site.banner_image, site.logo):
            if field:
                og_image = abs_url(field.url)
                break
    if not og_image:
        og_image = abs_url(settings.STATIC_URL + 'images/logo.png')

    return {
        'seo_site_url': base,
        'seo_canonical': canonical,
        'seo_robots': robots,
        'seo_og_image': og_image,
        'seo_google_verification': settings.GOOGLE_SITE_VERIFICATION,
        'seo_bing_verification': settings.BING_SITE_VERIFICATION,
    }
