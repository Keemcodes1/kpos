from django.template.loader import render_to_string
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

def generate_invoice_pdf(invoice):
    try:
        import weasyprint
        context = {'invoice': invoice, 'items': invoice.items.all()}
        html_string = render_to_string('invoices/invoice_pdf.html', context)
        pdf_file = weasyprint.HTML(string=html_string).write_pdf()
        return pdf_file
    except Exception as e:
        logger.error(f"PDF Generation failed: {e}")
        return None
