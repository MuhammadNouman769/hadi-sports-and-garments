from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class Testimonial(models.Model):
    customer_name = models.CharField(max_length=150)
    customer_role = models.CharField(max_length=150, blank=True, help_text="e.g. 'Cricket Coach, Lahore'")
    photo = models.ImageField(upload_to='testimonials/', blank=True, null=True)
    rating = models.PositiveSmallIntegerField(
        default=5, validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    message = models.TextField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.customer_name

    @property
    def photo_url(self):
        return self.photo.url if self.photo else '/static/images/testimonials/default-avatar.svg'
