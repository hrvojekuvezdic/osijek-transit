from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('home.urls')),
    path('lines/', include('transit.urls')),
    path('delays/', include('delays.urls')),
    path('accounts/', include('accounts.urls')),
    path('complaints/', include('complaints.urls')),
]
