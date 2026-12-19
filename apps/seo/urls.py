from django.urls import path, re_path
from . import views

urlpatterns = [
    path('robots.txt', views.robots_txt, name='robots-txt'),
    path('sitemap.xml', views.sitemap_xml, name='sitemap-xml'),
    path('sitemap.txt', views.sitemap_txt, name='sitemap-txt'),
    path('BingSiteAuth.xml', views.bing_site_auth, name='bing-site-auth'),
    re_path(r'^(?P<filename>google[0-9a-zA-Z]+\.html)$', views.google_verification, name='google-verification'),
    re_path(r'^(?P<key>[0-9a-zA-Z-]{8,128})\.txt$', views.indexnow_key, name='indexnow-key'),
]
