from django import forms
from django.contrib.auth.forms import UserCreationForm

from bookings.phone import normalize_phone

from .models import User


class SignupForm(UserCreationForm):
    """Creates the owner's login and their business in one step."""

    business_name = forms.CharField(
        max_length=120, label='Business name',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Glam by Wanjiku'}),
    )
    phone = forms.CharField(
        max_length=20, label='Business phone (M-Pesa)',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 0712 345 678'}),
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ['username', 'email']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'you@example.com'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['email'].required = True
        # Bootstrap classes on the password fields that UserCreationForm adds
        for name in ['password1', 'password2']:
            self.fields[name].widget.attrs['class'] = 'form-control'

    def clean_phone(self):
        try:
            return normalize_phone(self.cleaned_data['phone'])
        except ValueError as e:
            raise forms.ValidationError(str(e))
