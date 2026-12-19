from django.conf import settings
from django.urls import path, re_path, include
from django.views.static import serve
from apps.main.views import error_404, error_500

urlpatterns = [
    path('', include('apps.seo.urls')),  # robots.txt, sitemap.xml/.txt, Bing/Google verification
    path('', include('apps.main.urls')),
    path('', include('apps.products.urls')),
    path('cart/', include('apps.cart.urls')),
    path('orders/', include('apps.orders.urls')),
    path('contact/', include('apps.contact.urls')),
    path('dashboard/', include('apps.dashboard.urls')),
]

# Media (uploaded logo/product images) - served directly via django.views.static.serve
# so it works even with DEBUG=False. This is fine ONLY for local testing;
# on a real live server, let Nginx/Apache or cloud storage serve /media/ instead.
urlpatterns += [
    re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
]

if settings.DEBUG:
    from django.conf.urls.static import static
    urlpatterns += static(settings.STATIC_URL, document_root=settings.BASE_DIR / 'static')
    # Preview-only routes: Django only renders 404.html/500.html when DEBUG=False,
    # so these let you check their design while developing (DEBUG=True).
    urlpatterns += [
        path('test-404/', error_404, name='test-404'),
        path('test-500/', error_500, name='test-500'),
    ]

handler404 = 'apps.main.views.error_404'
handler500 = 'apps.main.views.error_500'