from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.login, name='login'),
    path('logout/', views.logout, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('profile/remove-favorite-line/<int:pk>/', views.remove_favorite_line, name='remove_favorite_line'),
    path('profile/undo-remove-favorite-line/<int:pk>/', views.undo_remove_favorite_line, name='undo_remove_favorite_line'),
    path('profile/remove-favorite-station/<int:pk>/', views.remove_favorite_station, name='remove_favorite_station'),
    path('profile/undo-remove-favorite-station/<int:pk>/', views.undo_remove_favorite_station, name='undo_remove_favorite_station'),
]
