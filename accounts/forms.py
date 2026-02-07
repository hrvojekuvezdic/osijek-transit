from django.contrib.auth.forms import AdminUserCreationForm, UserChangeForm
from .models import CustomUser

# inheriting from UserCreationForm crashes admin when trying to add user
# because it is missing usable_password field, AdminUserCreationForm is the workaround
class CustomUserCreationForm(AdminUserCreationForm):
    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'role')

class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'role')