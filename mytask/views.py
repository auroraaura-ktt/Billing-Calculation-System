from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import transaction
from django.utils import timezone
from datetime import date
from .models import Bill, BillItem, Customer


def home(request):
    """Landing page showing summary statistics."""
    context = {
        'total_bills': Bill.objects.count(),
        'total_customers': Customer.objects.count(),
        'recent_bills': Bill.objects.all()[:5],
        'total_revenue': sum(bill.total for bill in Bill.objects.filter(status='paid')),
    }
    return render(request, 'home.html', context)


def dashboard(request):
    """Dashboard with monthly billing overview."""
    today = date.today()
    month = int(request.GET.get('month', today.month))
    year = int(request.GET.get('year', today.year))

    # Filter bills by month/year
    month_bills = Bill.objects.filter(date__year=year, date__month=month)
    paid_bills = month_bills.filter(status='paid')
    pending_bills = month_bills.filter(status='pending')

    context = {
        'month': month,
        'year': year,
        'bill_count': month_bills.count(),
        'paid_total': sum(bill.total for bill in paid_bills),
        'pending_total': sum(bill.total for bill in pending_bills),
        'customer_count': Customer.objects.count(),
        'recent_bills': Bill.objects.all()[:5],
    }
    return render(request, 'dashboard.html', context)


def calculator(request):
    """Quick bill calculator without saving."""
    result = None
    if request.method == 'POST':
        customer_name = request.POST.get('customer_name', '')
        bill_month = request.POST.get('bill_month', '')
        descriptions = request.POST.getlist('description')
        quantities = request.POST.getlist('quantity')
        prices = request.POST.getlist('unit_price')

        items = []
        subtotal = 0
        for desc, qty, price in zip(descriptions, quantities, prices):
            if desc.strip() and qty and price:
                qty = int(qty)
                price = float(price)
                line_total = qty * price
                subtotal += line_total
                items.append({
                    'description': desc.strip(),
                    'quantity': qty,
                    'unit_price': price,
                    'line_total': line_total,
                })

        tax_amount = subtotal * 0.05
        total = subtotal + tax_amount

        result = {
            'customer_name': customer_name,
            'bill_month': bill_month,
            'items': items,
            'subtotal': subtotal,
            'tax_amount': tax_amount,
            'total': total,
        }

    return render(request, 'calculator.html', {'result': result})


# ---------- Bill Views ----------

def bill_list(request):
    """List all bills with search and status filter."""
    bills = Bill.objects.all()
    status = request.GET.get('status', '')
    search = request.GET.get('q', '')
    month = request.GET.get('month', '')
    year = request.GET.get('year', '')

    if status:
        bills = bills.filter(status=status)
    if search:
        bills = bills.filter(
            bill_number__icontains=search
        ) | bills.filter(customer__name__icontains=search)
    if month:
        bills = bills.filter(date__month=month)
    if year:
        bills = bills.filter(date__year=year)

    context = {
        'bills': bills,
        'statuses': Bill.STATUS_CHOICES,
        'current_status': status,
        'search': search,
        'month': month,
        'year': year,
    }
    return render(request, 'bill_list.html', context)


def bill_create(request):
    """Create a new bill with line items."""
    customers = Customer.objects.all()

    if request.method == 'POST':
        customer_id = request.POST.get('customer')
        date = request.POST.get('date')
        status = request.POST.get('status', 'draft')
        notes = request.POST.get('notes', '')

        if not customer_id:
            messages.error(request, 'Please select a customer.')
            return render(request, 'bill_form.html', {'customers': customers})

        customer = get_object_or_404(Customer, id=customer_id)

        with transaction.atomic():
            bill = Bill.objects.create(
                customer=customer,
                date=date,
                status=status,
                notes=notes,
            )

            # Process line items
            descriptions = request.POST.getlist('description')
            quantities = request.POST.getlist('quantity')
            prices = request.POST.getlist('unit_price')

            for desc, qty, price in zip(descriptions, quantities, prices):
                if desc.strip() and qty and price:
                    BillItem.objects.create(
                        bill=bill,
                        description=desc.strip(),
                        quantity=int(qty),
                        unit_price=float(price),
                    )

        messages.success(request, f'Bill {bill.bill_number} created successfully!')
        return redirect('bill_detail', bill_id=bill.id)

    return render(request, 'bill_form.html', {'customers': customers})


def bill_edit(request, bill_id):
    """Edit an existing bill."""
    bill = get_object_or_404(Bill, id=bill_id)
    customers = Customer.objects.all()

    if request.method == 'POST':
        customer_id = request.POST.get('customer')
        date = request.POST.get('date')
        status = request.POST.get('status', 'draft')
        notes = request.POST.get('notes', '')

        if not customer_id:
            messages.error(request, 'Please select a customer.')
            return render(request, 'bill_form.html', {
                'customers': customers,
                'bill': bill,
                'items': bill.items.all(),
                'is_edit': True,
            })

        customer = get_object_or_404(Customer, id=customer_id)

        with transaction.atomic():
            bill.customer = customer
            bill.date = date
            bill.status = status
            bill.notes = notes
            bill.save()

            # Delete existing items and recreate
            bill.items.all().delete()

            descriptions = request.POST.getlist('description')
            quantities = request.POST.getlist('quantity')
            prices = request.POST.getlist('unit_price')

            for desc, qty, price in zip(descriptions, quantities, prices):
                if desc.strip() and qty and price:
                    BillItem.objects.create(
                        bill=bill,
                        description=desc.strip(),
                        quantity=int(qty),
                        unit_price=float(price),
                    )

        messages.success(request, f'Bill {bill.bill_number} updated successfully!')
        return redirect('bill_detail', bill_id=bill.id)

    return render(request, 'bill_form.html', {
        'customers': customers,
        'bill': bill,
        'items': bill.items.all(),
        'is_edit': True,
    })


def bill_detail(request, bill_id):
    """View a single bill with all calculations."""
    bill = get_object_or_404(Bill, id=bill_id)
    context = {
        'bill': bill,
        'items': bill.items.all(),
    }
    return render(request, 'bill_detail.html', context)


def bill_delete(request, bill_id):
    """Delete a bill."""
    bill = get_object_or_404(Bill, id=bill_id)
    if request.method == 'POST':
        bill_number = bill.bill_number
        bill.delete()
        messages.success(request, f'Bill {bill_number} deleted successfully!')
        return redirect('bill_list')
    return render(request, 'bill_confirm_delete.html', {'bill': bill})


def bill_update_status(request, bill_id):
    """Update the status of a bill."""
    bill = get_object_or_404(Bill, id=bill_id)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Bill.STATUS_CHOICES):
            bill.status = new_status
            bill.save()
            messages.success(request, f'Bill {bill.bill_number} status updated to {bill.get_status_display()}.')
    return redirect('bill_detail', bill_id=bill.id)


def bill_mark_paid(request, bill_id):
    """Mark a bill as paid."""
    bill = get_object_or_404(Bill, id=bill_id)
    if request.method == 'POST':
        bill.status = 'paid'
        bill.save()
        messages.success(request, f'Bill {bill.bill_number} marked as paid!')
    return redirect('bill_detail', bill_id=bill.id)


# ---------- Customer Views ----------

def customer_list(request):
    """List all customers."""
    customers = Customer.objects.all()
    search = request.GET.get('q', '')
    if search:
        customers = customers.filter(name__icontains=search)
    return render(request, 'customer_list.html', {'customers': customers, 'search': search})


def customer_create(request):
    """Create a new customer."""
    if request.method == 'POST':
        name = request.POST.get('name')
        phone = request.POST.get('phone', '')
        email = request.POST.get('email', '')
        address = request.POST.get('address', '')

        if not name:
            messages.error(request, 'Customer name is required.')
            return render(request, 'customer_form.html')

        customer = Customer.objects.create(
            name=name,
            phone=phone,
            email=email,
            address=address,
        )
        messages.success(request, f'Customer "{customer.name}" created successfully!')
        return redirect('customer_list')

    return render(request, 'customer_form.html')


def customer_edit(request, customer_id):
    """Edit an existing customer."""
    customer = get_object_or_404(Customer, id=customer_id)

    if request.method == 'POST':
        name = request.POST.get('name')
        phone = request.POST.get('phone', '')
        email = request.POST.get('email', '')
        address = request.POST.get('address', '')

        if not name:
            messages.error(request, 'Customer name is required.')
            return render(request, 'customer_form.html', {'customer': customer, 'is_edit': True})

        customer.name = name
        customer.phone = phone
        customer.email = email
        customer.address = address
        customer.save()
        messages.success(request, f'Customer "{customer.name}" updated successfully!')
        return redirect('customer_list')

    return render(request, 'customer_form.html', {'customer': customer, 'is_edit': True})


def customer_delete(request, customer_id):
    """Delete a customer."""
    customer = get_object_or_404(Customer, id=customer_id)
    if request.method == 'POST':
        name = customer.name
        customer.delete()
        messages.success(request, f'Customer "{name}" deleted successfully!')
        return redirect('customer_list')
    return render(request, 'customer_confirm_delete.html', {'customer': customer})