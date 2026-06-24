from django.urls import path, include
from django.contrib import admin
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/schema', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/accounts/', include('apps.accounts.urls')),
    path('api/orders/', include('apps.orders.urls')),
    path('api/carriers/', include('apps.carriers.urls')),
    path('api/packages/', include('apps.packages.urls')),
]

# اضافه کردن مسیرهای رسانه برای حالت توسعه
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)