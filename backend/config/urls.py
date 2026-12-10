from django.contrib import admin
from django.urls import include, path

admin.site.site_header = 'risav platform admin'
admin.site.site_title = 'risav admin'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('tenants.urls')),
    path('api/', include('catalog.urls')),
    path('api/', include('scheduling.urls')),
    path('api/', include('bookings.urls')),
    path('api/', include('payments.urls')),
    path('', include('accounts.urls')),
]
