from django import forms
from apps.orders.models import Customer


class CheckoutForm(forms.ModelForm):
    payment_method = forms.ChoiceField(
        choices=[('Cash on Delivery', 'Cash on Delivery'), ('Bank Transfer', 'Bank Transfer')],
        initial='Cash on Delivery',
    )
    notes = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}), required=False)

    class Meta:
        model = Customer
        fields = ['name', 'phone', 'email', 'address', 'city']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full Name'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '03xx-xxxxxxx'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email (optional)'}),
            'address': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Street Address'}),
            'city': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'City'}),
        }
