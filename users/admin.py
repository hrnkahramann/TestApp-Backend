from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DefaultUserAdmin
from .models import CustomUser, UserActivity
from .forms import CustomUserChangeForm, CustomUserCreationForm

class UserActivityInline(admin.TabularInline):
    model = UserActivity
    extra = 1

class CustomUserAdmin(DefaultUserAdmin):
    form = CustomUserChangeForm
    add_form = CustomUserCreationForm
    inlines = [UserActivityInline]
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name', 'email')}),
        ('Permissions', {
            'fields': (
                'is_active', 'is_staff', 'is_superuser',
                'can_edit_user', 'can_delete_user',
                'can_edit_scenario', 'can_delete_scenario',
                'user_permissions', 
                'groups',
            ),
        }),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 
                    'can_edit_user', 'can_delete_user', 'can_edit_scenario', 'can_delete_scenario')
    list_filter = ('is_staff', 'is_superuser', 'is_active')

try:
    admin.site.unregister(CustomUser)
except admin.sites.NotRegistered:
    pass

admin.site.register(CustomUser, CustomUserAdmin)
