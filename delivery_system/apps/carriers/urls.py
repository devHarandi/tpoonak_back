from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CarrierTypeViewSet, CarrierTypeListView

router = DefaultRouter()
router.register(r'carrier-types', CarrierTypeViewSet, basename='carrier-types')

urlpatterns = [
    path('', include(router.urls)),
    path('carrier-types/list', CarrierTypeListView.as_view(), name='carrier-type-list'),
]