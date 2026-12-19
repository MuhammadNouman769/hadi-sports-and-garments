"""
Django settings for Hadi Sports project.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / '.env')

# ==========================================================
# CORE / SECURITY
# ==========================================================
SECRET_KEY = os.environ.get('SECRET_KEY', 'django-insecure-change-this-key-in-production-hadisports')

DEBUG = os.environ.get('DEBUG', 'True') == 'True'

ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', '127.0.0.1,localhost').split(',')

# ==========================================================
# APPLICATIONS
# NOTE: django.contrib.admin is intentionally NOT used.
# All store/content management happens through apps.dashboard
# (a custom, industry-style dashboard) instead of /admin/.
# ==========================================================
INSTALLED_APPS = [
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.humanize',

    # Local apps
    'apps.main',
    'apps.products',
    'apps.cart',
    'apps.orders',
    'apps.contact',
    'apps.testimonials',
    'apps.dashboard',
    'apps.seo',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'core.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'apps.main.context_processors.site_settings',
                'apps.main.context_processors.menu_services',
                'apps.products.context_processors.categories_menu',
                'apps.cart.context_processors.cart_summary',
                'apps.seo.context_processors.seo',
            ],
        },
    },
]

WSGI_APPLICATION = 'core.wsgi.application'

# ==========================================================
# DATABASE
# ==========================================================
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# ==========================================================
# PASSWORD VALIDATION
# ==========================================================
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# ==========================================================
# INTERNATIONALIZATION
# ==========================================================
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Asia/Karachi'
USE_I18N = True
USE_TZ = True

# ==========================================================
# STATIC & MEDIA FILES
# ==========================================================
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'
# Manifest (hashed) storage needs `collectstatic`, so only use it in production.
# In development (DEBUG=True) plain storage is used and everything works without collectstatic.
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": (
            "django.contrib.staticfiles.storage.StaticFilesStorage" if DEBUG
            else "whitenoise.storage.CompressedManifestStaticFilesStorage"
        ),
    },
}

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ==========================================================
# AUTH REDIRECTS (dashboard uses its own login, not /admin/)
# ==========================================================
LOGIN_URL = 'dashboard:login'
LOGIN_REDIRECT_URL = 'dashboard:index'
LOGOUT_REDIRECT_URL = 'dashboard:login'

# ==========================================================
# MESSAGES
# ==========================================================
from django.contrib.messages import constants as messages
MESSAGE_TAGS = {
    messages.ERROR: 'danger',
}

# ==========================================================
# SITE-WIDE DEFAULTS (fallback values before SiteSettings row exists)
# ==========================================================
SITE_NAME = 'Hadi Sports'
DEFAULT_WHATSAPP_NUMBER = os.environ.get('WHATSAPP_NUMBER', '923001234567')
DEFAULT_CONTACT_EMAIL = os.environ.get('CONTACT_EMAIL', 'info@hadisports.com')


# ==========================================================
# SEO (see apps/seo and DEPLOYMENT.md)
# ==========================================================
# Public address of the live site, WITHOUT trailing slash. Used for canonical
# links, sitemap.xml, sitemap.txt, robots.txt and structured data.
SITE_URL = os.environ.get('SITE_URL', 'https://hadisports.com').rstrip('/')
# Google Search Console - use ONE of: meta tag content, or the HTML file name (google1234abcd.html)
GOOGLE_SITE_VERIFICATION = os.environ.get('GOOGLE_SITE_VERIFICATION', '')
GOOGLE_VERIFICATION_FILE = os.environ.get('GOOGLE_VERIFICATION_FILE', '')
# Bing Webmaster Tools - meta tag content (msvalidate.01) and/or BingSiteAuth.xml <user> code
BING_SITE_VERIFICATION = os.environ.get('BING_SITE_VERIFICATION', '')
BING_AUTH_CODE = os.environ.get('BING_AUTH_CODE', '')
# IndexNow key (served at /<key>.txt); used by `manage.py submit_indexnow`
INDEXNOW_KEY = os.environ.get('INDEXNOW_KEY', '')
