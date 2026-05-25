from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Service, ServiceRequest, Assignment
from rest_framework_simplejwt.tokens import RefreshToken


class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'full_name', 'phone', 'role', 'is_staff', 'is_active', 'get_full_token')
    list_filter = ('role', 'is_staff', 'is_active')
    search_fields = ('username', 'full_name', 'phone')
    
    fieldsets = UserAdmin.fieldsets + (
        ('Дополнительные поля', {'fields': ('role', 'phone', 'full_name')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Дополнительные поля', {'fields': ('role', 'phone', 'full_name')}),
    )

    def get_full_token(self, obj):
        """Показывает полный токен в колонке (будет длинный)"""
        try:
            refresh = RefreshToken.for_user(obj)
            return str(refresh.access_token)
        except Exception:
            return 'Токен недоступен'
    get_full_token.short_description = 'Access Token (полный)'

    actions = ['show_access_token']

    def show_access_token(self, request, queryset):
        for user in queryset:
            refresh = RefreshToken.for_user(user)
            access = str(refresh.access_token)
            self.message_user(request, f'Токен для {user.username}: {access}')
    show_access_token.short_description = 'Показать полный Access Token для выбранных пользователей'


admin.site.register(User, CustomUserAdmin)
admin.site.register(Service)
admin.site.register(ServiceRequest)
admin.site.register(Assignment)