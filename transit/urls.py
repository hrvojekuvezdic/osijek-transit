from django.urls import path

from . import views

app_name = 'transit'

urlpatterns = [
    # lines
    path('', views.line_list, name='line_list'),
    path('<int:line_id>/', views.line_detail, name='line_detail'),
    path('create/', views.line_create, name='line_create'),
    path('<int:line_id>/edit/', views.line_edit, name='line_edit'),
    path('<int:line_id>/delete/', views.line_delete, name='line_delete'),

    # stations
    path('stations/<int:station_id>/', views.station_detail, name='station_detail'),
    path('<int:line_id>/add-station/', views.add_station_to_line, name='add_station_to_line'),
    path('stations/<int:station_id>/edit/', views.station_edit, name='station_edit'),
    path('stations/<int:station_id>/delete/', views.station_delete, name='station_delete'),

    # schedules
    path('stations/<int:station_id>/regenerate-schedules/', views.regenerate_schedules, name='regenerate_schedules'),

    # favorites
    path('<int:line_id>/toggle-line-favorite/', views.toggle_line_favorite, name='toggle_line_favorite'),
    path('stations/<int:station_id>/toggle-station-favorite/', views.toggle_station_favorite, name='toggle_station_favorite'),

    # live tracking
    path('tracking/', views.tracking, name='tracking'),
    path('api/routes/<str:line_number>/', views.get_line_routes, name='api_line_routes'),

    # info panel
    path('info/', views.info_panel, name='info_panel'),
    path('info/<int:info_id>/', views.info_detail, name='info_detail'),
    path('info/create/', views.info_create, name='info_create'),
    path('info/delete/<int:info_id>/', views.info_delete, name='info_delete'),

    # export to pdf
    path('stations/<int:station_id>/pdf/', views.station_schedule_to_pdf, name='station_schedule_to_pdf'),

    # vehicles
    path('vehicles/assign/', views.assign_vehicle, name='assign_vehicle'),
    path('vehicles/', views.vehicle_list, name='vehicle_list'),
    path('vehicles/create/', views.vehicle_create, name='vehicle_create'),
    path('vehicles/<int:vehicle_id>/delete/', views.vehicle_delete, name='vehicle_delete'),
]
