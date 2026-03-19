from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/',    admin.site.urls),
    path('',          include('accounts.urls')),
    path('rides/',    include('rides.urls')),
    path('payments/', include('payments.urls')),
    path('api/accounts/', include('accounts.api_urls')),
    path('api/rides/',    include('rides.api_urls')),
    path('api/payments/', include('payments.api_urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
