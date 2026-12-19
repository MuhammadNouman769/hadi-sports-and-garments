from xml.sax.saxutils import escape

from django.conf import settings
from django.http import Http404, HttpResponse
from django.views.decorators.cache import cache_control
from django.views.decorators.http import require_GET

from .utils import get_public_urls, site_url

_cache = cache_control(public=True, max_age=3600)


@require_GET
@_cache
def robots_txt(request):
    base = site_url()
    lines = [
        'User-agent: *',
        'Allow: /',
        '',
        '# Private / transactional areas - nothing useful for search results',
        'Disallow: /dashboard/',
        'Disallow: /cart/',
        'Disallow: /orders/',
        '',
        '# Duplicate search / sort URLs (the clean category and product pages are indexed instead)',
        'Disallow: /*?q=',
        'Disallow: /*&q=',
        'Disallow: /*?sort=',
        'Disallow: /*&sort=',
        '',
        f'Sitemap: {base}/sitemap.xml',
        f'Sitemap: {base}/sitemap.txt',
        '',
    ]
    return HttpResponse('\n'.join(lines), content_type='text/plain; charset=utf-8')


@require_GET
@_cache
def sitemap_xml(request):
    out = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">',
    ]
    for e in get_public_urls():
        out.append('  <url>')
        out.append(f'    <loc>{escape(e["loc"])}</loc>')
        if e['lastmod']:
            out.append(f'    <lastmod>{e["lastmod"].isoformat()}</lastmod>')
        out.append(f'    <changefreq>{e["changefreq"]}</changefreq>')
        out.append(f'    <priority>{e["priority"]}</priority>')
        for img in e['images']:
            out.append('    <image:image>')
            out.append(f'      <image:loc>{escape(img)}</image:loc>')
            if e.get('image_title'):
                out.append(f'      <image:title>{escape(e["image_title"])}</image:title>')
            out.append('    </image:image>')
        out.append('  </url>')
    out.append('</urlset>')
    return HttpResponse('\n'.join(out), content_type='application/xml; charset=utf-8')


@require_GET
@_cache
def sitemap_txt(request):
    body = '\n'.join(e['loc'] for e in get_public_urls()) + '\n'
    return HttpResponse(body, content_type='text/plain; charset=utf-8')


@require_GET
def bing_site_auth(request):
    """/BingSiteAuth.xml - Bing Webmaster Tools XML-file verification."""
    code = settings.BING_AUTH_CODE
    if not code:
        raise Http404
    body = f'<?xml version="1.0"?>\n<users>\n\t<user>{escape(code)}</user>\n</users>\n'
    return HttpResponse(body, content_type='application/xml; charset=utf-8')


@require_GET
def google_verification(request, filename):
    """/google<token>.html - Google Search Console HTML-file verification."""
    if not settings.GOOGLE_VERIFICATION_FILE or filename != settings.GOOGLE_VERIFICATION_FILE:
        raise Http404
    return HttpResponse(f'google-site-verification: {filename}', content_type='text/html; charset=utf-8')


@require_GET
def indexnow_key(request, key):
    """/<INDEXNOW_KEY>.txt - proves to Bing/IndexNow that you own the site."""
    if not settings.INDEXNOW_KEY or key != settings.INDEXNOW_KEY:
        raise Http404
    return HttpResponse(settings.INDEXNOW_KEY, content_type='text/plain; charset=utf-8')
