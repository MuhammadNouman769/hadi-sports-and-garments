# Hadi Sports - Django E-commerce (WhatsApp orders + custom dashboard)

No Django admin is used. All management happens in the custom dashboard at `/dashboard/`.

## Quick start
```bash
python -m venv venv && source venv/bin/activate     # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations main products orders contact testimonials
python manage.py migrate
python scripts/seed_data.py        # 50 products, reviews, customers, orders, services, FAQs, admin user
python manage.py runserver
```
- Website:   http://127.0.0.1:8000/
- Dashboard: http://127.0.0.1:8000/dashboard/   (user `admin`, password `admin12345` - change it!)

## Change WhatsApp number / email
Dashboard -> **WhatsApp & Site Settings**. Digits only with country code (e.g. `923001234567`).
The header, footer, floating button, product "Order" buttons and checkout link update instantly.

## How ordering works
Cart -> Checkout form -> order saved (Customer, Order, OrderItems) -> success page with a
"Send Order on WhatsApp" button that opens `wa.me/<number>` with the full order pre-filled.

## Structure
`apps/main` (home, pages, site settings, services, FAQs) - `apps/products` (categories, products, reviews)
`apps/cart` - `apps/orders` - `apps/contact` - `apps/testimonials` - `apps/dashboard` - `apps/utils`

## Production notes
Set `DEBUG=False`, a strong `SECRET_KEY` and `ALLOWED_HOSTS` in `.env`, run `python manage.py collectstatic`,
and serve with `gunicorn core.wsgi`. Product images are uploaded via the dashboard (demo products use a placeholder).
Receipts (`/orders/invoice/<order>/`) are printable HTML - add xhtml2pdf/weasyprint for true PDF files.
