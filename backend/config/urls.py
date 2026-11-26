from django.contrib import admin
from django.urls import include, path

admin.site.site_header = 'BookPesa platform admin'
admin.site.site_title = 'BookPesa admin'

urlpatterns = [
    path('admin/', admin.site.urls),
    # JSON API used by the React app
    path('api/', include('tenants.urls')),
    path('api/', include('catalog.urls')),
    path('api/', include('scheduling.urls')),
    path('api/', include('bookings.urls')),
    path('api/', include('payments.urls')),
    # Django template pages: landing, signup, login
    path('', include('accounts.urls')),
]
