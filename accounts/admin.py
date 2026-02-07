from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .forms import CustomUserCreationForm, CustomUserChangeForm
from .models import CustomUser

class CustomUserAdmin(UserAdmin):
    add_form = CustomUserCreationForm
    form = CustomUserChangeForm
    model = CustomUser
    list_display = ['username', 'email', 'role', 'is_staff']
    filter_horizontal = ['groups', 'user_permissions']

    fieldsets = UserAdmin.fieldsets + (
        ('Additional info', {'fields': ('role',)}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Additional info', {'fields': ('role', 'groups')}),
    )

admin.site.register(CustomUser, CustomUserAdmin)
 