from .models import Item
from django import forms

class SellItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = [
            'name',
            'brand',
            'category',
            'size',
            'condition',
            'price',
            'image',
            'pickuplocation',
            'description'
        ]
        # Adding Bootstrap classes for styling
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Vintage Leather Jacket'}),
            'brand': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Zara, H&M'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'size': forms.Select(attrs={'class': 'form-control'}),
            'condition': forms.Select(attrs={'class': 'form-control'}),
            'price': forms.NumberInput(attrs={'class': 'form-control'}),
            'pickuplocation': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class ContactForm(forms.Form):
    name = forms.CharField(max_length=500, label="Name")
    email = forms.EmailField(max_length=500, label="Email")
    comment = forms.CharField(label='', widget=forms.Textarea(
                        attrs={'placeholder': 'Enter your message here'}))