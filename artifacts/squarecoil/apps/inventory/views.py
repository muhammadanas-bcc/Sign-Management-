from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, F
from .models import Inventory, Supplier, StockTransaction
from .forms import InventoryForm, StockTransactionForm, SupplierForm


@login_required
def inventory_list(request):
    items = Inventory.objects.select_related('category', 'supplier').all()
    search = request.GET.get('q', '')
    low_stock = request.GET.get('low_stock', '')
    if search:
        items = items.filter(name__icontains=search)
    if low_stock:
        items = [i for i in items if i.is_low_stock]
    total_value = sum(i.total_value for i in Inventory.objects.all())
    low_stock_count = sum(1 for i in Inventory.objects.all() if i.is_low_stock)
    return render(request, 'inventory/list.html', {
        'items': items, 'search': search, 'low_stock': low_stock,
        'total_value': total_value, 'low_stock_count': low_stock_count,
    })


@login_required
def inventory_create(request):
    form = InventoryForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Inventory item added.')
        return redirect('inventory:list')
    return render(request, 'inventory/form.html', {'form': form, 'title': 'Add Inventory Item'})


@login_required
def inventory_update(request, pk):
    item = get_object_or_404(Inventory, pk=pk)
    form = InventoryForm(request.POST or None, instance=item)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Inventory item updated.')
        return redirect('inventory:list')
    return render(request, 'inventory/form.html', {'form': form, 'title': f'Edit: {item.name}', 'item': item})


@login_required
def stock_transaction(request, pk):
    item = get_object_or_404(Inventory, pk=pk)
    form = StockTransactionForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        transaction = form.save(commit=False)
        transaction.inventory = item
        transaction.performed_by = request.user
        if transaction.transaction_type == 'IN':
            item.current_stock += transaction.quantity
        elif transaction.transaction_type == 'OUT':
            if item.current_stock < transaction.quantity:
                messages.error(request, 'Insufficient stock.')
                return render(request, 'inventory/transaction.html', {'form': form, 'item': item})
            item.current_stock -= transaction.quantity
        else:
            item.current_stock = transaction.quantity
        item.save()
        transaction.save()
        messages.success(request, f'Stock {transaction.get_transaction_type_display()} recorded.')
        return redirect('inventory:list')
    return render(request, 'inventory/transaction.html', {'form': form, 'item': item})


@login_required
def supplier_list(request):
    suppliers = Supplier.objects.all()
    return render(request, 'inventory/supplier_list.html', {'suppliers': suppliers})


@login_required
def supplier_create(request):
    form = SupplierForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Supplier added.')
        return redirect('inventory:supplier_list')
    return render(request, 'inventory/supplier_form.html', {'form': form, 'title': 'Add Supplier'})
