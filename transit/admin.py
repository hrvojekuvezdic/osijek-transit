from django.contrib import admin
from .models import Line, Station, LineStation, Schedule, Vehicle, Route, InfoPanel, FavoriteLine, FavoriteStation


class LineStationInline(admin.TabularInline):
    model = LineStation
    extra = 1
    fields = ['station', 'direction', 'order']
    ordering = ['direction', 'order']


class LineAdmin(admin.ModelAdmin):
    list_display = ['number', 'name', 'color', 'is_active']
    search_fields = ['number', 'name']
    list_filter = ['is_active']
    inlines = [LineStationInline]


class StationAdmin(admin.ModelAdmin):
    list_display = ['name', 'address']
    search_fields = ['name', 'address']
    ordering = ['name']


class LineStationAdmin(admin.ModelAdmin):
    list_display = ['line', 'station', 'direction', 'order']
    list_filter = ['line', 'direction']
    search_fields = ['line__number', 'station__name']
    ordering = ['line', 'direction', 'order']


class ScheduleAdmin(admin.ModelAdmin):
    list_display = ['get_line', 'get_station', 'get_direction', 'arrival_time', 'day_type']
    list_filter = ['day_type', 'line_station__line', 'line_station__direction']
    search_fields = ['line_station__station__name', 'line_station__line__number']
    ordering = ['line_station__line__number', 'line_station__order', 'day_type', 'arrival_time']
    
    @admin.display(description='Linija', ordering='line_station__line__number')
    def get_line(self, obj):
        return obj.line_station.line.number
    
    @admin.display(description='Stanica', ordering='line_station__station__name')
    def get_station(self, obj):
        return obj.line_station.station.name
    
    @admin.display(description='Smjer', ordering='line_station__direction')
    def get_direction(self, obj):
        return obj.line_station.get_direction_display()


class VehicleAdmin(admin.ModelAdmin):
    list_display = ['vehicle_id', 'line', 'status', 'latitude', 'longitude', 'speed', 'last_updated']
    list_filter = ['status', 'line', 'current_direction']
    search_fields = ['vehicle_id', 'line__number', 'line__name']
    readonly_fields = ['last_updated']


class RouteAdmin(admin.ModelAdmin):
    list_display = ['line', 'direction', 'name', 'distance', 'duration', 'created_at']
    list_filter = ['line', 'direction']
    readonly_fields = ['created_at', 'updated_at']


admin.site.register(Line, LineAdmin)
admin.site.register(Station, StationAdmin)
admin.site.register(LineStation, LineStationAdmin)
admin.site.register(Schedule, ScheduleAdmin)
admin.site.register(Vehicle, VehicleAdmin)
admin.site.register(Route, RouteAdmin)
admin.site.register(InfoPanel)
admin.site.register(FavoriteLine)
admin.site.register(FavoriteStation)