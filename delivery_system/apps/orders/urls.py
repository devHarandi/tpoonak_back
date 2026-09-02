from django.urls import path
from .views import (
    OrderCreateView, UserOrdersView, AllOrdersView,
    OrderDetailView, OrderStatusUpdateView, OrderManagementUpdateView, OrderImageUploadView,
    VehicleTypeListView, OrderCanCreate, SystemSettingsView, SystemSettingsUpdateView,
    AllOrdersCarrierView
)

urlpatterns = [
    path('create', OrderCreateView.as_view(), name='order-create'),
    path('can-create-order', OrderCanCreate.as_view(), name='can-create-order'),
    path('my-orders', UserOrdersView.as_view(), name='user-orders'),
    path('all-orders', AllOrdersView.as_view(), name='all-orders'),
    path('all-orders-carrier', AllOrdersCarrierView.as_view(), name='all-orders-carrier'),
    path('<int:order_id>', OrderDetailView.as_view(), name='order-detail'),
    path('<int:order_id>/status', OrderStatusUpdateView.as_view(), name='order-status-update'),
    path('<int:order_id>/manage', OrderManagementUpdateView.as_view(), name='order-management-update'),
    path('<int:order_id>/images', OrderImageUploadView.as_view(), name='order-image-upload'),
    path('vehicle-types', VehicleTypeListView.as_view(), name='vehicle-type-list'),
    path('settings', SystemSettingsView.as_view(), name='settings'),
    path('change-status-setting', SystemSettingsUpdateView.as_view(), name='cange-status-settings'),
]
