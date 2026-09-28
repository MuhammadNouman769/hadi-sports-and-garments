from django.db import models
from django.urls import reverse
from django.db.models import Avg

from .product_category import ProductCategory


class Product(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True)
    category = models.ForeignKey(
        ProductCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='products'
    )
    sku = models.CharField(max_length=40, unique=True)
    brand = models.CharField(max_length=100, blank=True, default='Hadi Sports')
    short_description = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)

    price = models.DecimalField(max_digits=10, decimal_places=2)
    discount_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    stock = models.PositiveIntegerField(default=0)

    image = models.ImageField(upload_to='products/', blank=True, null=True)
    image_2 = models.ImageField(upload_to='products/', blank=True, null=True)
    image_3 = models.ImageField(upload_to='products/', blank=True, null=True)

    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('products:product-detail', kwargs={'slug': self.slug})

    @property
    def final_price(self):
        return self.discount_price if self.discount_price else self.price

    @property
    def discount_percent(self):
        if self.discount_price and self.price:
            return round((1 - (self.discount_price / self.price)) * 100)
        return 0

    @property
    def in_stock(self):
        return self.stock > 0

    @property
    def image_url(self):
        return self.image.url if self.image else '/static/images/products/placeholder.svg'

    @property
    def gallery_images(self):
        """All uploaded image URLs (main first); falls back to the placeholder."""
        urls = [f.url for f in (self.image, self.image_2, self.image_3) if f]
        return urls or [self.image_url]

    @property
    def hover_image_url(self):
        """Second image shown when hovering a product card (None if only one image)."""
        return self.image_2.url if self.image and self.image_2 else None

    @property
    def average_rating(self):
        avg = self.reviews.filter(is_approved=True).aggregate(avg=Avg('rating'))['avg']
        return round(avg, 1) if avg else 0

    @property
    def review_count(self):
        return self.reviews.filter(is_approved=True).count()
