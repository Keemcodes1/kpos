import os
import django
from django.utils import timezone

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kpos_project.settings')
django.setup()

from users.models import CustomUser
from inventory.models import Category, Supplier, Product, StockAdjustment
from sales.models import Sale, SaleItem
from invoices.models import Invoice, InvoiceItem

def run_checks():
    print("Checking Models...")
    
    # 1. User
    user, created = CustomUser.objects.get_or_create(username='testadmin', email='admin@test.com', role='admin')
    user.set_password('password123')
    user.save()
    print(f"User created: {user}")

    # 2. Inventory
    cat, _ = Category.objects.get_or_create(name='Electronics')
    sup, _ = Supplier.objects.get_or_create(name='Tech Distributor')
    prod, _ = Product.objects.get_or_create(
        sku='TEST001',
        defaults={
            'name': 'Test Laptop',
            'category': cat,
            'supplier': sup,
            'cost_price': 500.00,
            'selling_price': 800.00,
            'stock_quantity': 10
        }
    )
    print(f"Product created: {prod}")
    
    # Stock Adj
    adj = StockAdjustment.objects.create(product=prod, quantity=5, reason='restock')
    print(f"Adjustment created: {adj}")

    # 3. Sales
    sale = Sale.objects.create(user=user, total_amount=1600.00)
    item = SaleItem.objects.create(sale=sale, product=prod, quantity=2, price=800.00)
    print(f"Sale created: {sale} with item {item}")

    # 4. Invoices
    inv = Invoice.objects.create(
        client_name='Client A',
        invoice_number='INV-001',
        due_date=timezone.now().date()
    )
    inv_item = InvoiceItem.objects.create(
        invoice=inv,
        product=prod,
        quantity=1,
        unit_price=800.00
    )
    print(f"Invoice created: {inv} with item {inv_item}")

    print("ALL CHECKS PASSED")

if __name__ == '__main__':
    run_checks()
