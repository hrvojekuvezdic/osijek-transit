from django.urls import path

from . import views

app_name = 'transit'

urlpatterns = [
    path('', views.line_list, name='line_list'),
    path('<int:line_id>/', views.line_detail, name='line_detail'),
    path('station/<int:station_id>/', views.station_detail, name='station_detail'),
]
