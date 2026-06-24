from django.urls import path
from .views import PackageCreateView, PackageDetailView, PackageListView, PackageUpdateView, PackageDeleteView

urlpatterns = [
    path('create', PackageCreateView.as_view(), name='package_create'),
    path('<int:package_id>', PackageDetailView.as_view(), name='package_detail'),
    path('list', PackageListView.as_view(), name='package_list'),
    path('<int:package_id>/update', PackageUpdateView.as_view(), name='package_update'),
]