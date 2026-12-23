from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User


class SignupForm(UserCreationForm):
    ROLE_CHOICES = [
        ('farmer', 'Farmer'),
        ('customer', 'Customer'),
        ('seller', 'Product Seller'),
    ]
    role = forms.ChoiceField(choices=ROLE_CHOICES, widget=forms.RadioSelect)
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=50, required=True)
    last_name = forms.CharField(max_length=50, required=True)

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'role',
                  'password1', 'password2']

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("This email is already registered.")
        return email


class LoginForm(AuthenticationForm):
    role = forms.ChoiceField(
        choices=[
            ('farmer', 'Farmer'),
            ('customer', 'Customer'),
            ('seller', 'Product Seller'),
            ('manager', 'Manager'),
        ],
        widget=forms.RadioSelect
    )

    def clean(self):
        cleaned = super().clean()
        username = cleaned.get('username')
        password = cleaned.get('password')
        role = cleaned.get('role')

        if username and password and role:
            from django.contrib.auth import authenticate
            user = authenticate(username=username, password=password)
            if user:
                if user.role != role:
                    raise forms.ValidationError(
                        f"This account is not registered as a {role}. "
                        f"Your role is {user.get_role_display()}."
                    )
                if not user.is_verified and role != 'manager':
                    raise forms.ValidationError("Please verify your email first.")
                cleaned['user'] = user
        return cleaned