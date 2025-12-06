from rest_framework import viewsets
from rest_framework.decorators import action
from django.http import HttpResponse
from .models import Invoice, InvoiceItem
from .serializers import InvoiceSerializer, InvoiceItemSerializer
from .utils import generate_invoice_pdf

class InvoiceViewSet(viewsets.ModelViewSet):
    queryset = Invoice.objects.all()
    serializer_class = InvoiceSerializer

    @action(detail=True, methods=['get'])
    def pdf(self, request, pk=None):
        invoice = self.get_object()
        pdf = generate_invoice_pdf(invoice)
        if pdf is None:
            # Fallback to HTML if PDF generation fails
            from django.template.loader import render_to_string
            context = {'invoice': invoice, 'items': invoice.items.all()}
            html = render_to_string('invoices/invoice_pdf.html', context)
            return HttpResponse(html, content_type='text/html')
            
        response = HttpResponse(pdf, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{invoice.invoice_number}.pdf"'
        return response

class InvoiceItemViewSet(viewsets.ModelViewSet):
    queryset = InvoiceItem.objects.all()
    serializer_class = InvoiceItemSerializer

# --- Template Views ---
from django.views.generic import ListView, DetailView, CreateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy

class InvoiceListView(LoginRequiredMixin, ListView):
    model = Invoice
    template_name = 'invoices/invoice_list.html'
    context_object_name = 'invoices'

class InvoiceDetailView(LoginRequiredMixin, DetailView):
    model = Invoice
    template_name = 'invoices/invoice_detail.html'

class InvoiceCreateView(LoginRequiredMixin, CreateView):
    model = Invoice
    fields = ['client_name', 'client_email', 'invoice_number', 'due_date', 'status', 'vat_rate', 'discount_amount']
    template_name = 'invoices/invoice_form.html'
    success_url = reverse_lazy('invoice-list')
