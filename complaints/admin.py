from django.contrib import admin
from .models import Complaint, ComplaintMessage

admin.site.register(Complaint)
admin.site.register(ComplaintMessage)