from django.contrib import admin
from .models import Line, Station, Schedule

class LineAdmin(admin.ModelAdmin):
    list_display = ['number', 'name', 'color']
    search_fields = ['number', 'name']

class StationAdmin(admin.ModelAdmin):
    list_display = ['name', 'line', 'direction', 'order']
    list_filter = ['line', 'direction']
    search_fields = ['name', 'address']
    ordering = ['line', 'direction', 'order']

class ScheduleAdmin(admin.ModelAdmin):
    list_display = ['station', 'arrival_time', 'day_type']

    # double underscore operator needed - schedule has station FK, station has line FK
    list_filter = ['day_type', 'station__line']

    ordering = ['station', 'day_type', 'arrival_time']

admin.site.register(Line, LineAdmin)
admin.site.register(Station, StationAdmin)
admin.site.register(Schedule, ScheduleAdmin)
