"""
Seed the Hadi Sports database with demo data:
  categories, 50 products, ~200 reviews, 25 customers, 60 orders,
  testimonials, services, FAQs, site settings and a dashboard admin user.

Usage (from project root, after `python manage.py migrate`):
    python scripts/seed_data.py
"""
import os
import sys
import random
from datetime import timedelta
from decimal import Decimal

import django
from django.utils.text import slugify
from django.utils import timezone

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.main.models import SiteSettings, ServiceSection, FAQ
from apps.products.models import ProductCategory, Product, Review
from apps.orders.models import Customer, Order, OrderItem
from apps.testimonials.models import Testimonial
from apps.contact.models import ContactMessage

random.seed(42)

# ------------------------------------------------------------------ categories
CATEGORIES = {
    "Cricket": ("baseball-ball", ["Cricket Bats", "Cricket Balls", "Cricket Bags", "Batting Equipment", "Cricket Accessories"]),
    "Football": ("futbol", ["Footballs", "Football Footwear", "Football Training", "Futsal Balls", "Football Accessories"]),
    "Badminton": ("shuttlecock", ["Badminton Rackets", "Badminton Footwear", "Badminton Clothing", "Badminton Racket Bags", "Badminton Accessories"]),
    "Tennis": ("table-tennis", ["Tennis Rackets", "Tennis Balls", "Tennis Clothing", "Tennis Footwear", "Tennis Racket Bags"]),
    "Fitness & Exercise": ("dumbbell", ["Cardio Equipment", "Gym & Weight Balls", "Fitness Gear & Supports", "Gym & Yoga Wear", "Dumbbells & Weights"]),
    "Running": ("running", ["Running Clothing", "Running Footwear", "Activity Trackers"]),
    "Cycling": ("bicycle", ["Bikes", "Cycling Accessories", "Cycling Clothing", "Bike Computers", "Bike Racks"]),
    "Swimming": ("swimmer", ["Men's Swimwear", "Girl's Swimwear", "Boy's Swimwear", "Swimming Accessories"]),
    "Yoga": ("pray", ["Yoga Mats", "Yoga Blocks", "Yoga Blankets", "Yoga Accessories"]),
    "Boxing & MMA": ("fist-raised", ["Boxing Gloves", "Boxing Sets", "MMA Gloves", "Boxing & MMA Clothing"]),
    "Camping & Hiking": ("campground", ["Bags & Backpacks", "Sleeping Bags & Bedding", "Coolers", "Camping & Hiking Clothing"]),
    "Golf": ("golf-ball", ["Golf Bags", "Golf Balls", "Golf Clothing", "Golf Drivers", "Golf Accessories"]),
    "Squash": ("table-tennis", ["Squash Accessories", "Squash Balls", "Squash Clothing", "Squash Footwear", "Squash Racket Bags"]),
    "Table Tennis": ("table-tennis", ["Table Tennis Rackets", "Table Tennis Balls", "Table Tennis Blades", "Table Tennis Accessories"]),
    "Basketball": ("basketball-ball", ["Basketballs", "Basketball Hoops", "Basketball Accessories"]),
    "Padel Tennis": ("table-tennis", ["Padel Accessories", "Padel Balls", "Padel Footwear", "Padel Racket Bags"]),
    "Snooker & Pool": ("bullseye", ["Cue Cases", "Pool Tables", "Snooker Accessories"]),
    "Hockey": ("hockey-puck", ["Hockey Sticks", "Hockey Gloves", "Hockey Bags", "Hockey Grips"]),
}

# Top-level ACCESSORY categories (grouped separately in the header's "Accessories" menu)
ACCESSORY_CATEGORIES = {
    "Bags & Backpacks": ("bag", ["Sports Bags", "Gym Bags", "Backpacks", "Duffel Bags"]),
    "Sports Watches": ("clock", ["Activity Trackers", "Sport Watches For Men", "Sport Watches For Women"]),
    "Caps": ("hat-cowboy", ["Baseball Caps", "Running Caps", "Golf Caps", "Sports Caps"]),
    "Water Bottles": ("tint", ["500 ml and Below", "501 to 1000 ml", "1001 to 1500 ml", "1501 to 2000 ml"]),
    "Shakers": ("blender", ["Shakers (upto 500 ml)", "Shakers (501-750 ml)", "Shakers (751-1000 ml)"]),
    "Socks": ("socks", ["Football Socks", "Running Socks", "Tennis Socks", "Gym Socks"]),
    "Towels": ("shapes", ["Gym Towels", "Swimming Towels", "Sports Towels"]),
    "Sports Eyewear": ("eye", ["Goggles", "Sunglasses", "Protective Eyewear"]),
    "Headbands": ("circle", ["Cotton Headbands", "Elastic Headbands", "Sweat Bands"]),
    "Pocket Tools": ("toolbox", ["Multi-tools", "Keychain Tools"]),
}

# Standalone FOOTWEAR categories not already covered as a sub-category above
# (they still show correctly in the header's "Footwear" menu via title matching)
STANDALONE_FOOTWEAR = ["Cricket Footwear", "Basketball Footwear", "Table Tennis Footwear",
                       "Hockey Footwear", "Trekking Footwear", "Swimming Beach Footwear"]


def unique_slug(title):
    base, slug, n = slugify(title), slugify(title), 1
    while ProductCategory.objects.filter(slug=slug).exists():
        slug = f"{base}-{n}"
        n += 1
    return slug


def seed_categories():
    for i, (name, (icon, subs)) in enumerate(CATEGORIES.items(), start=1):
        parent, _ = ProductCategory.objects.get_or_create(
            title=name, parent=None,
            defaults={'slug': unique_slug(name), 'icon': icon, 'display_order': i,
                     'nav_group': 'sport', 'is_active': True})
        for j, sub in enumerate(subs, start=1):
            ProductCategory.objects.get_or_create(
                title=sub, parent=parent,
                defaults={'slug': unique_slug(sub), 'display_order': j, 'is_active': True})

    for i, (name, (icon, subs)) in enumerate(ACCESSORY_CATEGORIES.items(), start=1):
        parent, _ = ProductCategory.objects.get_or_create(
            title=name, parent=None,
            defaults={'slug': unique_slug(name), 'icon': icon, 'display_order': i,
                     'nav_group': 'accessory', 'is_active': True})
        for j, sub in enumerate(subs, start=1):
            ProductCategory.objects.get_or_create(
                title=sub, parent=parent,
                defaults={'slug': unique_slug(sub), 'display_order': j, 'is_active': True})

    for i, title in enumerate(STANDALONE_FOOTWEAR, start=1):
        ProductCategory.objects.get_or_create(
            title=title, parent=None,
            defaults={'slug': unique_slug(title), 'display_order': 500 + i,
                     'nav_group': 'sport', 'is_active': True})

    print(f"Categories: {ProductCategory.objects.count()}")


# ------------------------------------------------------------------ products
# (parent category, sub-category, product title, brand, price)
PRODUCTS = [
    ("Cricket", "Cricket Bats", "English Willow Cricket Bat Pro Edition", "SS", 24500),
    ("Cricket", "Cricket Bats", "Kashmir Willow Hard Ball Bat", "Hadi Sports", 4800),
    ("Cricket", "Cricket Bats", "Tape Ball Power Bat", "Hadi Sports", 1900),
    ("Cricket", "Cricket Balls", "Leather Match Ball Red (Pack of 6)", "SG", 6200),
    ("Cricket", "Cricket Bags", "Wheelie Cricket Kit Bag XL", "Gray-Nicolls", 7800),
    ("Cricket", "Batting Equipment", "Premium Batting Gloves", "Kookaburra", 3400),
    ("Cricket", "Batting Equipment", "Lightweight Batting Pads", "GM", 5200),
    ("Cricket", "Cricket Accessories", "Cricket Helmet with Steel Grille", "Masuri", 8900),
    ("Football", "Footballs", "Match Football Size 5 Thermo-Bonded", "Adidas", 6500),
    ("Football", "Footballs", "Training Football Size 4", "Nike", 2800),
    ("Football", "Football Footwear", "Firm Ground Football Boots", "Puma", 9800),
    ("Football", "Football Training", "Agility Ladder & Cone Set", "Hadi Sports", 2200),
    ("Football", "Futsal Balls", "Indoor Futsal Ball", "Select", 3900),
    ("Badminton", "Badminton Rackets", "Carbon Fibre Badminton Racket", "Yonex", 8400),
    ("Badminton", "Badminton Footwear", "Non-Marking Court Shoes", "Li-Ning", 7200),
    ("Badminton", "Badminton Racket Bags", "6-Racket Thermal Bag", "Victor", 4600),
    ("Badminton", "Badminton Accessories", "Feather Shuttlecocks (Tube of 12)", "Yonex", 3300),
    ("Tennis", "Tennis Rackets", "Graphite Tennis Racket 27\"", "Wilson", 15500),
    ("Tennis", "Tennis Balls", "Pressurised Tennis Balls (Can of 3)", "Dunlop", 1600),
    ("Tennis", "Tennis Footwear", "All-Court Tennis Shoes", "Asics", 11800),
    ("Fitness & Exercise", "Dumbbells & Weights", "Adjustable Dumbbell Set 20kg", "Hadi Sports", 12500),
    ("Fitness & Exercise", "Gym & Weight Balls", "Anti-Burst Gym Ball 75cm", "Reebok", 2400),
    ("Fitness & Exercise", "Cardio Equipment", "Foldable Treadmill", "Hadi Sports", 68000),
    ("Fitness & Exercise", "Fitness Gear & Supports", "Resistance Band Set (5 Levels)", "Hadi Sports", 1800),
    ("Fitness & Exercise", "Gym & Yoga Wear", "Dri-Fit Training T-Shirt", "Nike", 3200),
    ("Running", "Running Footwear", "Cushioned Road Running Shoes", "Nike", 14500),
    ("Running", "Running Clothing", "Breathable Running Shorts", "Adidas", 2900),
    ("Running", "Activity Trackers", "Smart Fitness Band", "Xiaomi", 8500),
    ("Cycling", "Bikes", "21-Speed Mountain Bike 26\"", "Hadi Sports", 42000),
    ("Cycling", "Cycling Accessories", "Cycling Helmet Ventilated", "Giro", 4900),
    ("Swimming", "Men's Swimwear", "Chlorine-Resistant Swim Jammers", "Speedo", 3600),
    ("Swimming", "Swimming Accessories", "Anti-Fog Swimming Goggles", "Speedo", 2100),
    ("Yoga", "Yoga Mats", "Non-Slip Yoga Mat 6mm", "Hadi Sports", 2600),
    ("Yoga", "Yoga Blocks", "Cork Yoga Block (Pair)", "Manduka", 2300),
    ("Boxing & MMA", "Boxing Gloves", "Leather Boxing Gloves 12oz", "Everlast", 7400),
    ("Boxing & MMA", "Boxing Sets", "Punching Bag & Gloves Combo", "Hadi Sports", 16800),
    ("Boxing & MMA", "MMA Gloves", "Open-Finger MMA Gloves", "Venum", 4300),
    ("Camping & Hiking", "Bags & Backpacks", "45L Hiking Backpack", "Quechua", 9600),
    ("Camping & Hiking", "Sleeping Bags & Bedding", "3-Season Sleeping Bag", "Coleman", 6800),
    ("Golf", "Golf Balls", "Distance Golf Balls (Dozen)", "Titleist", 9900),
    ("Golf", "Golf Bags", "Lightweight Stand Golf Bag", "Callaway", 21000),
    ("Squash", "Squash Balls", "Double Yellow Dot Squash Balls", "Dunlop", 1400),
    ("Table Tennis", "Table Tennis Rackets", "Pro Table Tennis Racket", "Butterfly", 5600),
    ("Basketball", "Basketballs", "Indoor/Outdoor Basketball Size 7", "Spalding", 5400),
    ("Padel Tennis", "Padel Racket Bags", "Padel Racket Backpack", "Head", 8700),
    ("Hockey", "Hockey Sticks", "Composite Field Hockey Stick", "Grays", 13400),
    ("Sports Accessories", "Water Bottles", "Insulated Sports Bottle 750ml", "Hadi Sports", 1500),
    ("Sports Accessories", "Shakers", "Protein Shaker 700ml", "Hadi Sports", 900),
    ("Sports Accessories", "Gym Bags", "Duffel Gym Bag", "Under Armour", 5800),
    ("Sports Accessories", "Towels", "Quick-Dry Microfibre Sports Towel", "Hadi Sports", 1100),
]

DESCRIPTION = ("Built for performance and durability. Authentic product with manufacturer warranty, "
               "quality-checked by the Hadi Sports team before dispatch. Ideal for beginners and "
               "serious athletes alike. Free WhatsApp support for sizing and product advice.")


def seed_products():
    for i, (parent, sub, title, brand, price) in enumerate(PRODUCTS, start=1):
        cat = ProductCategory.objects.filter(title=sub, parent__title=parent).first()
        discount = Decimal(price) * Decimal('0.85') if i % 3 == 0 else None
        Product.objects.get_or_create(
            sku=f"HS-{1000 + i}",
            defaults=dict(
                title=title, slug=slugify(title) + f"-{i}", category=cat, brand=brand,
                short_description=f"{brand} {sub.lower()} - trusted quality at the best price.",
                description=DESCRIPTION, price=Decimal(price),
                discount_price=discount.quantize(Decimal('1')) if discount else None,
                stock=random.choice([0, 3, 8, 15, 25, 40, 60]), is_featured=(i % 5 == 0), is_active=True))
    print(f"Products: {Product.objects.count()}")


# ------------------------------------------------------------------ reviews
NAMES = ["Ahmed Raza", "Ali Hassan", "Bilal Khan", "Usman Tariq", "Hamza Sheikh", "Zain Malik", "Fatima Noor",
         "Ayesha Siddiqui", "Sara Iqbal", "Hassan Butt", "Omar Farooq", "Danish Javed", "Maryam Ali",
         "Imran Yousaf", "Kamran Akmal", "Saad Mehmood", "Noman Ashraf", "Hira Baig", "Asad Umar", "Talha Riaz",
         "Rabia Anwar", "Faisal Qureshi", "Adeel Chaudhry", "Sana Mirza", "Waqas Ahmad"]
CITIES = ["Lahore", "Karachi", "Islamabad", "Rawalpindi", "Faisalabad", "Multan", "Peshawar", "Sialkot", "Gujranwala"]
COMMENTS = {
    5: ["Excellent quality, exactly as described!", "Superb product, worth every rupee.", "Fast delivery and great packaging. Highly recommended!", "Best purchase this year, will buy again."],
    4: ["Very good quality, slightly pricey but worth it.", "Great product, delivery took a day longer than expected.", "Happy with the purchase, does the job well."],
    3: ["Decent product for the price.", "Average quality, okay for casual use."],
    2: ["Not quite what I expected, but customer support was helpful."],
}


def seed_reviews():
    if Review.objects.exists():
        return
    for p in Product.objects.all():
        for _ in range(random.randint(2, 6)):
            rating = random.choices([5, 4, 3, 2], weights=[55, 30, 10, 5])[0]
            r = Review.objects.create(product=p, customer_name=random.choice(NAMES), rating=rating,
                                      comment=random.choice(COMMENTS[rating]), is_approved=True)
            Review.objects.filter(pk=r.pk).update(created_at=timezone.now() - timedelta(days=random.randint(1, 150)))
    print(f"Reviews: {Review.objects.count()}")


# ------------------------------------------------------------------ customers & orders
def seed_orders():
    if Order.objects.exists():
        return
    customers = []
    for i, name in enumerate(NAMES):
        c = Customer.objects.create(
            name=name, phone=f"03{random.choice([0, 1, 2, 3, 4])}{random.randint(10000000, 99999999)}",
            email=f"{slugify(name).replace('-', '.')}@example.com" if i % 2 == 0 else "",
            address=f"House {random.randint(1, 250)}, Street {random.randint(1, 30)}", city=random.choice(CITIES))
        Customer.objects.filter(pk=c.pk).update(created_at=timezone.now() - timedelta(days=random.randint(5, 170)))
        customers.append(c)

    products = list(Product.objects.all())
    statuses = ['pending', 'confirmed', 'processing', 'shipped', 'delivered', 'delivered', 'delivered', 'cancelled']
    for n in range(60):
        cust = random.choice(customers)
        items = random.sample(products, random.randint(1, 4))
        subtotal = Decimal(0)
        order = Order.objects.create(order_number=f"HS-{100001 + n}", customer=cust,
                                     status=random.choice(statuses), shipping_fee=200,
                                     payment_method=random.choice(['Cash on Delivery', 'Cash on Delivery', 'Bank Transfer']),
                                     whatsapp_sent=True)
        for prod in items:
            qty = random.randint(1, 3)
            OrderItem.objects.create(order=order, product=prod, product_title=prod.title, price=prod.final_price, quantity=qty)
            subtotal += prod.final_price * qty
        order.subtotal, order.total_amount = subtotal, subtotal + 200
        order.save()
        Order.objects.filter(pk=order.pk).update(created_at=timezone.now() - timedelta(days=random.randint(0, 165)))
    print(f"Customers: {Customer.objects.count()}  Orders: {Order.objects.count()}")


# ------------------------------------------------------------------ content
def seed_content():
    s = SiteSettings.load()
    s.save()

    if not Testimonial.objects.exists():
        for name, role, msg in [
            ("Ahmed Raza", "Club Cricketer, Lahore", "The English willow bat I bought is fantastic. Delivery was quick and WhatsApp ordering was so easy."),
            ("Fatima Noor", "Yoga Instructor, Islamabad", "Great yoga mats and blocks. The team gave honest advice instead of pushing expensive items."),
            ("Bilal Khan", "Football Coach, Karachi", "I outfit my whole academy here. Consistent quality and fair prices."),
            ("Sara Iqbal", "Badminton Player, Faisalabad", "Restringing service was done same day and my racket feels brand new."),
            ("Usman Tariq", "Gym Owner, Multan", "Bought dumbbells and a treadmill for my gym. Excellent support after purchase."),
            ("Ayesha Siddiqui", "Runner, Lahore", "Found the perfect running shoes here after a proper fitting chat on WhatsApp."),
        ]:
            Testimonial.objects.create(customer_name=name, customer_role=role, message=msg, rating=5)

    if not ServiceSection.objects.exists():
        for i, (slug, title, icon, desc, pts) in enumerate([
            ("racket-restringing", "Racket Restringing", "fa-table-tennis-paddle-ball", "Professional restringing for badminton, tennis and squash rackets with your choice of string and tension.",
             "Badminton Restringing\nTennis Restringing\nSquash Restringing\nGrip Replacement\nTension Customization\nSame-Day Service"),
            ("bat-repair", "Cricket Bat Repair & Knocking-In", "fa-baseball-bat-ball", "Extend the life of your bat with expert repairs, toe guards, re-gripping and knocking-in.",
             "Bat Knocking-In\nCrack Repair\nToe Guard Fitting\nHandle Re-Grip\nEdge Repair\nOiling & Care"),
            ("custom-kits", "Custom Team Kits", "fa-shirt", "Design and order custom jerseys, shorts and tracksuits for your club, school or academy.",
             "Custom Jerseys\nTeam Logos & Names\nBulk Orders\nSublimation Printing\nSchool Uniforms\nFree Design Mock-ups"),
            ("equipment-maintenance", "Equipment Maintenance", "fa-screwdriver-wrench", "Keep gym and sports equipment in top shape with servicing and installation.",
             "Treadmill Servicing\nGym Equipment Assembly\nBicycle Tune-Up\nBall Re-Inflation\nBag Zip Repair\nOn-Site Visits"),
        ], start=1):
            ServiceSection.objects.create(slug=slug, title=title, icon=icon, description=desc, bullet_points=pts, display_order=i)

    if not FAQ.objects.exists():
        for i, (q, a) in enumerate([
            ("How do I place an order?", "Add products to your cart, fill in your delivery details at checkout and tap 'Place Order'. You'll be taken to WhatsApp with your order pre-filled - just press send."),
            ("What payment methods do you accept?", "Cash on Delivery and bank transfer."),
            ("How long does delivery take?", "2-4 working days for major cities and 4-7 days for other areas."),
            ("Can I return or exchange a product?", "Yes, unused items in original packaging can be returned or exchanged within 7 days."),
            ("Are your products genuine?", "Yes, we source directly from authorised distributors and manufacturers."),
            ("Do you offer repair services?", "Yes - restringing, bat repair, custom kits and equipment maintenance. See our Services page."),
        ], start=1):
            FAQ.objects.create(question=q, answer=a, display_order=i)

    if not ContactMessage.objects.exists():
        for name, subj, msg in [("Kamran Akmal", "Bulk order enquiry", "We need 30 jerseys for our club. Please share pricing."),
                                ("Hira Baig", "Racket restringing", "What are your restringing charges?"),
                                ("Asad Umar", "Delivery to Peshawar", "Do you deliver to Peshawar and how long does it take?")]:
            ContactMessage.objects.create(name=name, email=f"{slugify(name)}@example.com", subject=subj, message=msg)


def seed_admin():
    User = get_user_model()
    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser('admin', 'admin@hadisports.com', 'admin12345')
        print("Dashboard user created -> username: admin | password: admin12345 (change it!)")


if __name__ == "__main__":
    seed_categories()
    seed_products()
    seed_reviews()
    seed_orders()
    seed_content()
    seed_admin()
    print("\nDone. Run: python manage.py runserver  ->  http://127.0.0.1:8000/  and  /dashboard/")
