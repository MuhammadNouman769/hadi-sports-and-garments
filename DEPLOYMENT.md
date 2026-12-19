# Deployment + SEO Guide — Hadi Sports & Garments

Is project mein SEO ka poora setup `apps/seo` mein hai. Sab files **dynamic** hain: naya product add/hide karne par sitemap khud update ho jata hai, kuch dobara generate nahi karna.

## 1. SEO files jo ab site par milengi

| URL | Kaam |
|---|---|
| `/robots.txt` | Google/Bing ko batata hai kya crawl karna hai (dashboard, cart, orders, search/sort URLs blocked) + sitemap links |
| `/sitemap.xml` | Home, pages, categories (sirf jin mein products hon), sab active products + product images |
| `/sitemap.txt` | Wahi URLs plain-text list mein |
| `/BingSiteAuth.xml` | Bing Webmaster verification (jab `BING_AUTH_CODE` set ho) |
| `/google<code>.html` | Google Search Console HTML-file verification (jab `GOOGLE_VERIFICATION_FILE` set ho) |
| `/<INDEXNOW_KEY>.txt` | Bing IndexNow key file |

Har page par ab yeh bhi hai: unique title + meta description, canonical URL, Open Graph/Twitter tags, JSON-LD schema (store, website search, product + price + rating, breadcrumbs, FAQ). Cart, checkout, order, dashboard, 404/500 aur `?q=` / `?sort=` wale pages `noindex` hain.

## 2. `.env` mein yeh settings zaroor karein (server par)

```env
DEBUG=False
SECRET_KEY=<lamba-random-secret>
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
SITE_URL=https://yourdomain.com        # ASAL domain, https ke sath, end par / nahi
INDEXNOW_KEY=<already generated hai, change kar sakte hain>
# neeche wali verification values Search Console / Bing se milti hain (Section 5-6)
GOOGLE_SITE_VERIFICATION=
GOOGLE_VERIFICATION_FILE=
BING_SITE_VERIFICATION=
BING_AUTH_CODE=
```

**Sabse zaroori:** `SITE_URL` abhi default `https://hadisports.com` hai (email se andaza). Apna asal domain yahan likhein, warna sitemap/canonical galat domain dikhayenge.

`SITE_URL` ek hi version rakhein (`www` ya non-www) aur doosray ko nginx se 301 redirect karein (Section 3).

## 3. Deploy steps

```bash
# 1. code upload / git pull, phir:
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate          # is update mein koi new migration nahi
python manage.py collectstatic --noinput
sudo systemctl restart gunicorn   # apni service ka naam
```

Nginx mein HTTPS + ek canonical host (example: non-www):

```nginx
server { listen 80; server_name yourdomain.com www.yourdomain.com; return 301 https://yourdomain.com$request_uri; }
server { listen 443 ssl; server_name www.yourdomain.com; # ssl certs ...
         return 301 https://yourdomain.com$request_uri; }
server {
    listen 443 ssl; server_name yourdomain.com;
    # ssl_certificate ...; 
    location /media/  { alias /path/to/project/media/; }
    location /static/ { alias /path/to/project/staticfiles/; }
    location / { proxy_pass http://127.0.0.1:8000; proxy_set_header Host $host;
                 proxy_set_header X-Forwarded-Proto $scheme; }
}
```

Deploy ke baad check karein:

```bash
curl -I https://yourdomain.com/robots.txt      # 200
curl https://yourdomain.com/sitemap.xml | head  # apna domain nazar aaye
curl https://yourdomain.com/sitemap.txt | head
```

## 4. Google Search Console (sabse important)

1. <https://search.google.com/search-console> → **Add property**.
2. Best: **Domain** property → DNS mein TXT record daalein (koi file/env nahi chahiye).
   Ya **URL prefix** (`https://yourdomain.com`) → *HTML tag*: `content="..."` wali value `GOOGLE_SITE_VERIFICATION` mein daalein; ya *HTML file*: file ka naam (`google1234abcd.html`) `GOOGLE_VERIFICATION_FILE` mein daalein. Restart karke **Verify** dabayein.
3. **Sitemaps** → `sitemap.xml` submit karein.
4. **URL Inspection** → home page, `/products/` aur 5-10 top products ka URL daalein → **Request indexing**.
5. 3-7 din baad **Pages** report mein indexed pages check karein.

## 5. Bing Webmaster Tools

1. <https://www.bing.com/webmasters> → **Import from Google Search Console** (sabse aasan; verification + sitemap khud aa jata hai).
2. Ya manually: site add karein → verification code `BING_SITE_VERIFICATION` (meta) ya `BING_AUTH_CODE` (BingSiteAuth.xml) mein daalein → restart → Verify → `sitemap.xml` submit.
3. Instant submission (IndexNow), jab bhi naye products add karein:
   ```bash
   python manage.py submit_indexnow --dry-run   # list dekhne ke liye
   python manage.py submit_indexnow
   ```
   (Pehle check karein `https://yourdomain.com/<INDEXNOW_KEY>.txt` khulta hai.)

## 6. Google par top par aane ke liye (honest baat)

Ye files Google ko aapki site **dhoondhne aur samajhne** mein madad deti hain. Top rank ki guarantee koi nahi de sakta; usually 2-3 mahine aur achha content/backlinks lagte hain. Asal farq yeh karte hain:

- **Google Business Profile** banayein (Lahore address, phone, photos) — local search ("sports shop Lahore") mein sabse bada asar.
- **Dashboard mein content theek karein:** Site Settings mein `site_name` abhi `Hadi Sport` hai → `Hadi Sports & Garments` karein. Homepage `banner_title` mein keyword rakhein (jaise "Cricket, Football & Sports Gear in Pakistan"). Har product ka apna unique `short_description` aur `description` likhein (abhi seed data ki generic lines hain — duplicate text rank nahi karta).
- Product photos real aur saaf hon, aur `title` mein brand + type + size/model likhein.
- Facebook/Instagram/TikTok links Site Settings mein daalein (schema `sameAs` mein khud jayenge) aur un se website link karein.
- Local directories / Pakistani sports forums / social pages se backlinks banayein.
- Reviews approve karte rahein — rating schema se Google results mein stars aa sakte hain.

## 7. Masail

- **Sitemap "Couldn't fetch"**: `curl -I https://yourdomain.com/sitemap.xml` 200 de raha ho; `ALLOWED_HOSTS` mein domain ho; nginx `Host` header forward kar raha ho.
- **Sitemap mein galat domain**: `SITE_URL` theek karein, gunicorn restart.
- **Verification 404**: env value save karke gunicorn restart karna zaroori hai.
- Robots mein dashboard blocked hai magar login page ko public link na dein.
