from decimal import Decimal

from django.db import models
from django.utils import timezone


class Customer(models.Model):
    """Customer information for billing."""
    name = models.CharField(max_length=200)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


class Bill(models.Model):
    """A bill/invoice with multiple line items."""
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('cancelled', 'Cancelled'),
    ]

    bill_number = models.CharField(max_length=20, unique=True, editable=False)
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='bills'
    )
    date = models.DateField(default=timezone.now)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.bill_number:
            # Generate a unique bill number like BILL-2026-0001
            last_bill = Bill.objects.order_by('-id').first()
            next_num = (last_bill.id + 1) if last_bill else 1
            self.bill_number = f"BILL-{timezone.now().year}-{next_num:04d}"
        super().save(*args, **kwargs)

    @property
    def subtotal(self):
        """Sum of all line item totals before tax."""
        return sum((item.line_total for item in self.items.all()), Decimal('0.00'))

    @property
    def tax_amount(self):
        """5% tax on subtotal."""
        return (self.subtotal * Decimal('0.05')).quantize(Decimal('0.01'))

    @property
    def total(self):
        """Subtotal + tax."""
        return self.subtotal + self.tax_amount

    @property
    def item_count(self):
        """Total number of items on the bill."""
        return self.items.count()

    def __str__(self):
        return f"{self.bill_number} - {self.customer.name}"

    class Meta:
        ordering = ['-date', '-id']


class BillItem(models.Model):
    """Individual line item on a bill."""
    bill = models.ForeignKey(
        Bill,
        on_delete=models.CASCADE,
        related_name='items'
    )
    description = models.CharField(max_length=300)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    @property
    def line_total(self):
        """Quantity * unit price."""
        return self.quantity * self.unit_price

    def __str__(self):
        return f"{self.description} x{self.quantity}"

    class Meta:
        ordering = ['id']