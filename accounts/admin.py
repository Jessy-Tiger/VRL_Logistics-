from django.contrib import admin
from .models import User, NotificationSettings, LoginHistory


@admin.register(LoginHistory)
class LoginHistoryAdmin(admin.ModelAdmin):
    list_display = ('user', 'login_timestamp', 'ip_address', 'is_successful', 'device_type')
    list_filter = ('is_successful', 'device_type', 'login_timestamp')
    search_fields = ('user__email', 'ip_address')
    readonly_fields = ('login_timestamp', 'logout_timestamp', 'session_duration')
    date_hierarchy = 'login_timestamp'
    
    def has_add_permission(self, request):
        return False


# Register your models here.
admin.site.register(User)
admin.site.register(NotificationSettings)
