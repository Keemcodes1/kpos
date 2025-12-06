from rest_framework import viewsets
from .models import Sale, SaleItem
from .serializers import SaleSerializer, SaleItemSerializer

from django.views.generic import TemplateView, ListView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Sum, Count, F
from django.utils import timezone
from inventory.models import Product

class POSView(LoginRequiredMixin, TemplateView):
    template_name = 'sales/pos.html'

class PaymentView(LoginRequiredMixin, DetailView):
    model = Sale
    template_name = 'sales/payment.html'
    context_object_name = 'sale'

class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = timezone.now().date()
        
        # Sales Stats
        daily_sales = Sale.objects.filter(date_added__date=today)
        context['today_sales'] = daily_sales.aggregate(Sum('total_amount'))['total_amount__sum'] or 0
        context['today_orders_count'] = daily_sales.count()
        context['recent_sales'] = daily_sales.order_by('-date_added')[:5]

        # Inventory Stats
        context['total_products'] = Product.objects.count()
        low_stock = Product.objects.filter(stock_quantity__lte=F('reorder_level'))
        context['low_stock_count'] = low_stock.count()
        context['low_stock_products'] = low_stock[:5]
        
        return context

class SaleViewSet(viewsets.ModelViewSet):
    queryset = Sale.objects.all()
    serializer_class = SaleSerializer

class SaleItemViewSet(viewsets.ModelViewSet):
    queryset = SaleItem.objects.all()
    serializer_class = SaleItemSerializer
