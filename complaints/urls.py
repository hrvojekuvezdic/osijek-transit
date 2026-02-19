from django.urls import path
from . import views

app_name = 'complaints'

urlpatterns = [
    path('all/', views.complaint_list, name='list'),
    path('create/', views.complaint_create, name='create'),
    path('<int:complaint_id>/take/', views.complaint_take, name='take'),
    path('<int:complaint_id>/resolve/', views.complaint_resolve, name='resolve'),
    path('chat/<int:complaint_id>/', views.complaint_chat, name='chat'),
    path('', views.complaint_my, name='my'),
]
