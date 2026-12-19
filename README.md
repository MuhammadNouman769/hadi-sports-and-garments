# Hadi Sports & Garments

A modern **Django e-commerce website** for Hadi Sports & Garments with **WhatsApp ordering** and a fully custom management dashboard.

> **Note:** Django's default admin panel is not used. All website management is handled through the custom dashboard at `/dashboard/`.

## 🚀 Features

* 🛍️ Product catalog and categories
* 🛒 Shopping cart
* 📦 Checkout and order management
* 💬 WhatsApp-based order confirmation
* 👤 Customer management
* ⭐ Product reviews
* 🖼️ Product image management
* 📊 Custom admin/dashboard
* 🧾 Printable order invoices
* 📱 Responsive design
* ⚙️ Website and WhatsApp settings
* 🛠️ Services and FAQ management
* 💬 Testimonials management
* 📧 Contact management
* 🌱 Demo/seed data generator

---

## 🛠️ Tech Stack

* **Backend:** Python, Django
* **Database:** PostgreSQL / SQLite
* **Frontend:** HTML, CSS, Bootstrap, JavaScript
* **Authentication:** Django Authentication
* **Ordering:** WhatsApp
* **Deployment:** Gunicorn
* **Static Files:** Django `collectstatic`

---

## 📂 Project Structure

```text
hadi-sports-and-garments/
│
├── apps/
│   ├── main/             # Home, pages, site settings, services, FAQs
│   ├── products/         # Categories, products, reviews
│   ├── cart/             # Shopping cart
│   ├── orders/           # Customers, orders, order items, invoices
│   ├── contact/          # Contact messages
│   ├── testimonials/     # Customer testimonials
│   ├── dashboard/        # Custom management dashboard
│   └── utils/            # Shared utilities
│
├── core/                 # Django project configuration
├── scripts/
│   └── seed_data.py      # Demo data generator
│
├── media/                # Uploaded product images
├── static/               # Static assets
├── templates/            # HTML templates
├── manage.py
├── requirements.txt
└── README.md
```

---

## ⚡ Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/MuhammadNouman769/hadi-sports-and-garments.git
cd hadi-sports-and-garments
```

### 2. Create and activate virtual environment

#### Linux / macOS

```bash
python3 -m venv venv
source venv/bin/activate
```

#### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Create migrations

```bash
python manage.py makemigrations main products orders contact testimonials
```

### 5. Apply migrations

```bash
python manage.py migrate
```

### 6. Seed demo data

```bash
python scripts/seed_data.py
```

The seed script creates demo data including:

* 50 products
* Product categories
* Product reviews
* Customers
* Orders
* Services
* FAQs
* Testimonials
* Dashboard/admin user

### 7. Run the development server

```bash
python manage.py runserver
```

---

## 🌐 URLs

### Website

```text
http://127.0.0.1:8000/
```

### Custom Dashboard

```text
http://127.0.0.1:8000/dashboard/
```

### Default Demo Credentials

```text
Username: admin
Password: admin12345
```

> ⚠️ **Important:** Change the default password before using the project in production.

---

## 💬 WhatsApp Ordering

The project uses WhatsApp instead of a traditional online payment/order gateway.

### Ordering Flow

```text
Products
   ↓
Add to Cart
   ↓
Checkout
   ↓
Customer Information
   ↓
Order Created
   ↓
Order Success Page
   ↓
Send Order on WhatsApp
```

After checkout, the order is saved in the database with:

* Customer
* Order
* Order Items
* Product details
* Quantity
* Pricing information

The customer can then click **"Send Order on WhatsApp"**.

The system opens:

```text
https://wa.me/<WHATSAPP_NUMBER>
```

with the complete order information pre-filled.

---

## 📱 WhatsApp & Site Settings

WhatsApp number and website contact settings can be managed from:

```text
Dashboard → WhatsApp & Site Settings
```

The WhatsApp number should be entered using:

```text
Country code + phone number
```

Example:

```text
923001234567
```

Do not use:

```text
+92 300 1234567
```

or:

```text
03001234567
```

Once updated, the new number is automatically used by:

* Header
* Footer
* Floating WhatsApp button
* Product Order buttons
* Checkout
* WhatsApp order links

---

## 🧾 Order Invoices

Printable HTML invoices are available through:

```text
/orders/invoice/<order>/
```

The invoice can be printed directly from the browser.

For generating actual PDF files, you can integrate:

* `xhtml2pdf`
* `WeasyPrint`

---

## 🖼️ Product Images

Product images can be uploaded and managed directly from the custom dashboard.

Demo products created by the seed script may use placeholder images.

---

## ⚙️ Production Setup

Before deploying to production, configure your environment variables in `.env`.

Example:

```env
DEBUG=False

SECRET_KEY=your-secure-secret-key

ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
```

Then run:

```bash
python manage.py collectstatic
```

Run database migrations:

```bash
python manage.py migrate
```

Start the application using Gunicorn:

```bash
gunicorn core.wsgi
```

For production, it is recommended to use:

```text
Nginx
   ↓
Gunicorn
   ↓
Django
   ↓
PostgreSQL
```

---

## 🔎 SEO & Deployment

Sitemap, robots.txt, Bing/Google verification, IndexNow and structured data are built in (`apps/seo`).
See **[DEPLOYMENT.md](DEPLOYMENT.md)** for go-live and Google/Bing setup steps.

---

## 🔐 Security

For production deployment:

* Set `DEBUG=False`
* Use a strong `SECRET_KEY`
* Configure `ALLOWED_HOSTS`
* Use PostgreSQL
* Change the default dashboard password
* Keep `.env` out of Git
* Configure secure cookies and HTTPS
* Configure proper media/static storage

---

## 📌 Future Improvements

Possible future improvements include:

* Online payment integration
* Product search
* Advanced product filtering
* Wishlist
* Stock management
* Discount/coupon system
* Order status notifications
* Customer accounts
* Email notifications
* PDF invoice generation
* Sales analytics
* Advanced dashboard reports
* Multi-vendor support

---

## 👨‍💻 Developer

**Muhammad Nouman**

Python / Django / DRF Backend Developer

GitHub:
https://github.com/MuhammadNouman769

---

## 📄 License

This project is developed for Hadi Sports & Garments.

Add an appropriate open-source license if you plan to distribute the source code publicly.
