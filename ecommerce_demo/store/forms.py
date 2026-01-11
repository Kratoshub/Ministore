from django import forms


class CheckoutForm(forms.Form):
    full_name = forms.CharField(max_length=120, widget=forms.TextInput(attrs={"class": "form-control"}))
    email = forms.EmailField(required=False, widget=forms.EmailInput(attrs={"class": "form-control"}))
    phone = forms.CharField(required=False, max_length=30, widget=forms.TextInput(attrs={"class": "form-control"}))
    address = forms.CharField(required=False, max_length=255, widget=forms.TextInput(attrs={"class": "form-control"}))
    city = forms.CharField(required=False, max_length=80, widget=forms.TextInput(attrs={"class": "form-control"}))
    state = forms.CharField(required=False, max_length=80, widget=forms.TextInput(attrs={"class": "form-control"}))
    postal_code = forms.CharField(required=False, max_length=20, widget=forms.TextInput(attrs={"class": "form-control"}))
