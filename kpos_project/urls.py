from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
from rest_framework.routers import DefaultRouter
from users.views import UserViewSet
from inventory.views import CategoryViewSet, SupplierViewSet, ProductViewSet, StockAdjustmentViewSet
from sales.views import SaleViewSet, SaleItemViewSet, DashboardView, POSView, PaymentView
from invoices.views import InvoiceViewSet, InvoiceItemViewSet
from inventory.views import ProductListView, ProductCreateView, ProductUpdateView, ProductDeleteView
from invoices.views import InvoiceListView, InvoiceDetailView, InvoiceCreateView

router = DefaultRouter()
router.register(r'users', UserViewSet)
router.register(r'categories', CategoryViewSet)
router.register(r'suppliers', SupplierViewSet)
router.register(r'products', ProductViewSet)
router.register(r'stock-adjustments', StockAdjustmentViewSet)
router.register(r'sales', SaleViewSet)
router.register(r'sale-items', SaleItemViewSet)
router.register(r'invoices', InvoiceViewSet)
router.register(r'invoice-items', InvoiceItemViewSet)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('accounts/login/', auth_views.LoginView.as_view(), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('dashboard/', DashboardView.as_view(), name='dashboard'),
    path('pos/', POSView.as_view(), name='pos'), # Added POS URL
    path('sales/<int:pk>/payment/', PaymentView.as_view(), name='sale-payment'),
    path('', DashboardView.as_view(), name='home'),
    
    # Inventory URLs
    path('inventory/products/', ProductListView.as_view(), name='product-list'),
    path('inventory/products/add/', ProductCreateView.as_view(), name='product-create'),
    path('inventory/products/<int:pk>/edit/', ProductUpdateView.as_view(), name='product-update'),
    path('inventory/products/<int:pk>/delete/', ProductDeleteView.as_view(), name='product-delete'),
    path('inventory/products/<int:pk>/delete/', ProductDeleteView.as_view(), name='product-delete'),

    # Invoice URLs
    path('invoices/', InvoiceListView.as_view(), name='invoice-list'),
    path('invoices/add/', InvoiceCreateView.as_view(), name='invoice-create'),
    path('invoices/<int:pk>/', InvoiceDetailView.as_view(), name='invoice-detail'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
