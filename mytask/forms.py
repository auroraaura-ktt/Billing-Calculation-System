from django import forms
from django.forms import inlineformset_factory

from .models import Bill, BillItem, Customer


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['name', 'phone', 'email', 'address']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Customer name'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone number'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email address'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Address'}),
        }


class BillForm(forms.ModelForm):
    class Meta:
        model = Bill
        fields = ['customer', 'date', 'status', 'notes']
        widgets = {
            'customer': forms.Select(attrs={'class': 'form-select'}),
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Optional notes'}),
        }


class BillItemForm(forms.ModelForm):
    class Meta:
        model = BillItem
        fields = ['description', 'quantity', 'unit_price']
        widgets = {
            'description': forms.TextInput(
                attrs={'class': 'form-control', 'placeholder': 'e.g. Electricity, Water, Rent'}
            ),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'step': 1}),
            'unit_price': forms.NumberInput(
                attrs={'class': 'form-control', 'min': 0, 'step': '0.01', 'placeholder': '0.00'}
            ),
        }


BillItemFormSet = inlineformset_factory(
    Bill,
    BillItem,
    form=BillItemForm,
    extra=3,
    can_delete=True,
    min_num=1,
    validate_min=True,
)


class QuickCalculatorForm(forms.Form):
    """Quick monthly bill calculator without saving to database."""

    customer_name = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Customer name (optional)'}),
    )
    bill_month = forms.DateField(
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'month'}),
        label='Billing month',
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['bill_month'].input_formats = ['%Y-%m']
