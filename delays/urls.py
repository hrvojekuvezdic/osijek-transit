from django.urls import path
from . import views

app_name = 'delays'

urlpatterns = [
    path('', views.delay_list, name='list'),
    path('create/', views.delay_create, name='create'),
    path('chat/', views.chat, name='chat'),
    path('resolve/<int:delay_id>/', views.resolve, name='resolve'),
    path('<int:delay_id>/', views.delay_detail, name='detail'),
    path('notifications/', views.delay_notifications, name='notifications'),
]
