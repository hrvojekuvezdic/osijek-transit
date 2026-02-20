from django.contrib import admin
from .models import Delay, ChatMessage

class DelayAdmin(admin.ModelAdmin):
    list_display = ['line', 'station', 'delay_type', 'delay_minutes', 'reported_by', 'reported_at', 'resolved']
    list_filter = ['delay_type', 'resolved', 'line', 'reported_at']

    # double underscore operator needed - delay has line FK, line has number field
    search_fields = ['description', 'line__number']
    
    readonly_fields = ['reported_at', 'reported_by']
    
    def save_model(self, request, obj, form, change):
        if not change:
            obj.reported_by = request.user
        super().save_model(request, obj, form, change)

admin.site.register(Delay, DelayAdmin)
admin.site.register(ChatMessage)