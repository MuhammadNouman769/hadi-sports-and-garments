from django.db import models
from django.urls import reverse


class ProductCategory(models.Model):
    NAV_GROUP_CHOICES = [
        ('sport', 'Sport (shown under Categories menu)'),
        ('accessory', 'Accessory (shown under Accessories menu)'),
    ]

    title = models.CharField(max_length=150)
    slug = models.SlugField(max_length=170, unique=True)
    parent = models.ForeignKey(
        'self', on_delete=models.CASCADE, null=True, blank=True, related_name='children'
    )
    icon = models.CharField(max_length=50, blank=True, help_text="FontAwesome icon name, e.g. 'shuttlecock'")
    nav_group = models.CharField(
        max_length=20, choices=NAV_GROUP_CHOICES, default='sport',
        help_text="Top-level categories only: which header dropdown this appears under."
    )
    image = models.ImageField(upload_to='categories/', blank=True, null=True)
    display_order = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['display_order', 'title']
        verbose_name = 'Product Category'
        verbose_name_plural = 'Product Categories'

    def __str__(self):
        if self.parent:
            return f"{self.parent.title} > {self.title}"
        return self.title

    def get_absolute_url(self):
        return reverse('products:category-detail', kwargs={'slug': self.slug})

    @property
    def is_parent(self):
        return self.parent_id is None

    @property
    def product_count(self):
        return self.products.filter(is_active=True).count()
