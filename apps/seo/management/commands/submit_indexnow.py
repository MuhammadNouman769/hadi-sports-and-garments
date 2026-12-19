"""Tell Bing (and other IndexNow search engines) about every public URL.

    python manage.py submit_indexnow            # submit all sitemap URLs
    python manage.py submit_indexnow --dry-run  # just print them
"""
import json
import urllib.error
import urllib.request
from urllib.parse import urlparse

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from apps.seo.utils import get_public_urls, site_url


class Command(BaseCommand):
    help = 'Submit all public URLs to IndexNow (Bing, Yandex, etc.).'

    def add_arguments(self, parser):
        parser.add_argument('--dry-run', action='store_true')

    def handle(self, *args, **opts):
        key = settings.INDEXNOW_KEY
        if not key:
            raise CommandError('INDEXNOW_KEY is not set in .env')
        base = site_url()
        host = urlparse(base).netloc
        urls = [e['loc'] for e in get_public_urls()]
        if opts['dry_run']:
            self.stdout.write('\n'.join(urls))
            self.stdout.write(f'\n{len(urls)} URLs (dry run, nothing sent)')
            return
        payload = json.dumps({
            'host': host, 'key': key,
            'keyLocation': f'{base}/{key}.txt', 'urlList': urls,
        }).encode('utf-8')
        req = urllib.request.Request(
            'https://api.indexnow.org/indexnow', data=payload,
            headers={'Content-Type': 'application/json; charset=utf-8'},
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                self.stdout.write(self.style.SUCCESS(f'IndexNow accepted {len(urls)} URLs (HTTP {resp.status})'))
        except urllib.error.HTTPError as exc:
            raise CommandError(
                f'IndexNow returned HTTP {exc.code}. 403 = key file not reachable at '
                f'{base}/{key}.txt yet; 422 = URLs do not match the host.'
            )
