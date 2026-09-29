from django import forms
from apps.main.models import SiteSettings, ServiceSection, FAQ
from apps.products.models import Product, ProductCategory
from apps.testimonials.models import Testimonial


class BootstrapMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            w = field.widget
            if isinstance(w, forms.CheckboxInput):
                w.attrs['class'] = 'form-check-input'
            elif isinstance(w, forms.Select):
                w.attrs['class'] = 'form-select'
            elif isinstance(w, forms.ClearableFileInput):
                w.attrs['class'] = 'form-control'
            else:
                w.attrs['class'] = 'form-control'


class ProductForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Product
        fields = ['title', 'slug', 'category', 'sku', 'brand', 'short_description', 'description',
                  'price', 'discount_price', 'stock', 'image', 'image_2', 'image_3',
                  'is_active', 'is_featured']
        widgets = {'description': forms.Textarea(attrs={'rows': 5})}


class CategoryForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = ProductCategory
        fields = ['title', 'slug', 'parent', 'nav_group', 'icon', 'image', 'display_order', 'is_active']


class SiteSettingsForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = SiteSettings
        exclude = ['updated_at']
        widgets = {'about_text': forms.Textarea(attrs={'rows': 4})}


class ServiceForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = ServiceSection
        fields = '__all__'
        widgets = {'description': forms.Textarea(attrs={'rows': 3}),
                   'bullet_points': forms.Textarea(attrs={'rows': 6})}


class FAQForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = FAQ
        fields = '__all__'
        widgets = {'answer': forms.Textarea(attrs={'rows': 4})}


class TestimonialForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Testimonial
        fields = ['customer_name', 'customer_role', 'photo', 'rating', 'message', 'is_active']
        widgets = {'message': forms.Textarea(attrs={'rows': 4})}
