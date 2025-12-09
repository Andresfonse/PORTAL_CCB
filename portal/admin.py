from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Count, Q
from django.utils import timezone
from datetime import timedelta
from .models import UserProfile, Report, HiddenReport, LoginHistory, Suggestion, ReportAccess

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'created_at', 'total_logins', 'last_login_time']
    list_filter = ['role', 'created_at']
    search_fields = ['user__username', 'user__email']
    readonly_fields = ['created_at', 'updated_at']
    
    def total_logins(self, obj):
        count = LoginHistory.objects.filter(user=obj.user, success=True).count()
        return format_html('<span style="color: green; font-weight: bold;">{}</span>', count)
    total_logins.short_description = 'Total Accesos'
    
    def last_login_time(self, obj):
        last_login = LoginHistory.objects.filter(user=obj.user, success=True).first()
        if last_login:
            return last_login.login_time.strftime('%d/%m/%Y %H:%M:%S')
        return '-'
    last_login_time.short_description = 'Último Acceso'


@admin.register(LoginHistory)
class LoginHistoryAdmin(admin.ModelAdmin):
    list_display = ['status_icon', 'username', 'login_time', 'ip_address', 'success']
    list_filter = ['success', 'login_time']
    search_fields = ['username', 'ip_address']
    readonly_fields = ['user', 'username', 'login_time', 'ip_address', 'user_agent', 'success']
    date_hierarchy = 'login_time'
    
    def status_icon(self, obj):
        if obj.success:
            return format_html('<span style="color: green; font-size: 20px;">✓</span>')
        return format_html('<span style="color: red; font-size: 20px;">✗</span>')
    status_icon.short_description = 'Estado'
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'is_construction', 'is_visible', 'order', 'total_accesses']
    list_filter = ['category', 'is_construction', 'is_visible']
    search_fields = ['title', 'description', 'report_id']
    list_editable = ['is_visible', 'order']
    readonly_fields = ['created_at', 'updated_at', 'total_accesses']
    
    fieldsets = (
        ('Información Básica', {
            'fields': ('report_id', 'title', 'description', 'category')
        }),
        ('Configuración', {
            'fields': ('url', 'is_construction', 'is_visible', 'order')
        }),
        ('Estadísticas', {
            'fields': ('total_accesses', 'created_at', 'updated_at')
        }),
    )
    
    def total_accesses(self, obj):
        count = ReportAccess.objects.filter(report=obj).count()
        return format_html('<span style="color: blue; font-weight: bold;">{}</span>', count)
    total_accesses.short_description = 'Accesos Totales'


@admin.register(Suggestion)
class SuggestionAdmin(admin.ModelAdmin):
    list_display = ['status_badge', 'username', 'subject', 'created_at', 'status']
    list_filter = ['status', 'created_at']
    search_fields = ['username', 'subject', 'message']
    readonly_fields = ['user', 'username', 'created_at']
    list_editable = ['status']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Información de la Sugerencia', {
            'fields': ('user', 'username', 'subject', 'message', 'created_at')
        }),
        ('Estado y Respuesta', {
            'fields': ('status', 'admin_response', 'responded_at')
        }),
    )
    
    def status_badge(self, obj):
        colors = {
            'pending': '#FFA500',
            'in_progress': '#2196F3',
            'completed': '#4CAF50',
            'rejected': '#F44336'
        }
        return format_html(
            '<span style="background: {}; color: white; padding: 5px 10px; border-radius: 5px; font-weight: bold;">{}</span>',
            colors.get(obj.status, '#999'),
            obj.get_status_display()
        )
    status_badge.short_description = 'Estado'
    
    def save_model(self, request, obj, form, change):
        if 'admin_response' in form.changed_data and obj.admin_response:
            obj.responded_at = timezone.now()
        super().save_model(request, obj, form, change)


@admin.register(ReportAccess)
class ReportAccessAdmin(admin.ModelAdmin):
    list_display = ['user', 'report', 'accessed_at']
    list_filter = ['accessed_at', 'report__category']
    search_fields = ['user__username', 'report__title']
    readonly_fields = ['user', 'report', 'accessed_at']
    date_hierarchy = 'accessed_at'
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False


@admin.register(HiddenReport)
class HiddenReportAdmin(admin.ModelAdmin):
    list_display = ['user', 'report', 'hidden_at']
    list_filter = ['hidden_at']
    search_fields = ['user__username', 'report__title']
    readonly_fields = ['hidden_at']

