from django.db import models
from django.core.exceptions import ValidationError


class SiteSettings(models.Model):
    """
    Singleton table (always pk=1) holding editable site-wide info:
    WhatsApp number, contact email, logo, socials, banner text, etc.
    Edited from the custom dashboard -> apps.dashboard (never /admin/).
    """
    site_name = models.CharField(max_length=150, default='Hadi Sports')
    tagline = models.CharField(max_length=200, blank=True, default='Premium Athletic Apparel')
    logo = models.ImageField(upload_to='site/', blank=True, null=True)
    favicon = models.ImageField(upload_to='site/', blank=True, null=True)

    # Contact
    whatsapp_number = models.CharField(
        max_length=20, default='923001234567',
        help_text="Digits only, with country code, no '+' or spaces. e.g. 923001234567"
    )
    contact_email = models.EmailField(default='info@hadisports.com')
    contact_phone = models.CharField(max_length=30, blank=True, default='+92 300 1234567')
    address = models.CharField(max_length=255, blank=True, default='Lahore, Pakistan')

    # Socials
    facebook_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    tiktok_url = models.URLField(blank=True)
    youtube_url = models.URLField(blank=True)

    # Slim promo bar shown at the very top of the header (leave blank to hide)
    promo_banner_text = models.CharField(
        max_length=255, blank=True,
        default='\U0001F69A Free Shipping on orders over Rs. 5,000'
    )

    # Homepage banner
    banner_title = models.CharField(max_length=200, blank=True, default='Gear Up. Play Hard.')
    banner_subtitle = models.CharField(
        max_length=255, blank=True,
        default='Premium sports equipment & athletic wear for every game.'
    )
    banner_image = models.ImageField(upload_to='site/', blank=True, null=True)

    # Footer / about
    about_text = models.TextField(
        blank=True,
        default='Hadi Sports is Pakistan\'s trusted destination for premium athletic '
                'apparel and sports equipment across every major sport.'
    )
    copyright_text = models.CharField(
        max_length=255, blank=True,
        default='© Hadi Sports. All rights reserved.'
    )

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Site Settings'
        verbose_name_plural = 'Site Settings'

    def clean(self):
        if not self.pk and SiteSettings.objects.exists():
            raise ValidationError('Only one Site Settings record may exist.')

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        pass  # prevent deletion of the singleton

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    @property
    def whatsapp_link(self):
        return f"https://wa.me/{self.whatsapp_number}"

    def __str__(self):
        return self.site_name


class ServiceSection(models.Model):
    """Powers the /services/ page (services.html) that the user already has."""
    slug = models.SlugField(max_length=100, unique=True, help_text="Used as the #anchor id on the services page")
    title = models.CharField(max_length=150)
    icon = models.CharField(max_length=50, default='fa-tools', help_text="FontAwesome class, e.g. fa-wrench")
    image = models.ImageField(upload_to='services/', blank=True, null=True)
    description = models.TextField()
    bullet_points = models.TextField(
        help_text='One service per line, e.g.\nRacket Restringing\nGrip Replacement'
    )
    display_order = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['display_order']

    def __str__(self):
        return self.title

    @property
    def services(self):
        return [line.strip() for line in self.bullet_points.splitlines() if line.strip()]

    @property
    def image_url(self):
        return self.image.url if self.image else '/static/images/services/default-service.svg'


class FAQ(models.Model):
    question = models.CharField(max_length=255)
    answer = models.TextField()
    display_order = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['display_order']
        verbose_name = 'FAQ'
        verbose_name_plural = 'FAQs'

    def __str__(self):
        return self.question
