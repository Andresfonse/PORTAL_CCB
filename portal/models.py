from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class UserProfile(models.Model):
    ROLES = [
        ('admin', 'Administrador'),
        ('telefonica', 'Telefonía'),
        ('juridico', 'Jurídico'),
        ('davivienda', 'Davivienda'),
        ('operaciones', 'Operaciones'),
        ('consulta', 'Consulta'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLES, default='consulta')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Perfil de Usuario"
        verbose_name_plural = "Perfiles de Usuarios"
    
    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"


class LoginHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='login_history', null=True, blank=True)

    username = models.CharField(max_length=150)
    login_time = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    success = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = "Historial de Acceso"
        verbose_name_plural = "Historial de Accesos"
        ordering = ['-login_time']
    
    def __str__(self):
        status = "✓" if self.success else "✗"
        return f"{status} {self.username} - {self.login_time.strftime('%d/%m/%Y %H:%M:%S')}"


class Report(models.Model):
    CATEGORIES = [
        ('juridico', '📊 Análisis Jurídico'),
        ('telefonica', '📞 Reportería Telefónica'),
        ('operacion', '🏢 Operación CAC'),
        ('davivienda', '🏦 Davivienda'),
        ('monitoreo', '🔧 Monitoreo y Control'),
    ]
    
    report_id = models.CharField(max_length=50, unique=True, verbose_name="ID Reporte")
    title = models.CharField(max_length=200, verbose_name="Título")
    description = models.TextField(verbose_name="Descripción")
    category = models.CharField(max_length=20, choices=CATEGORIES, verbose_name="Categoría")
    url = models.URLField(blank=True, null=True, verbose_name="URL Power BI")
    is_construction = models.BooleanField(default=False, verbose_name="En Construcción")
    is_visible = models.BooleanField(default=True, verbose_name="Visible")
    order = models.IntegerField(default=0, verbose_name="Orden")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Fecha Creación")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Última Actualización")
    
    class Meta:
        ordering = ['category', 'order', 'title']
        verbose_name = "Reporte"
        verbose_name_plural = "Reportes"
    
    def __str__(self):
        return f"{self.title} ({self.get_category_display()})"


class HiddenReport(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='hidden_reports')
    report = models.ForeignKey(Report, on_delete=models.CASCADE)
    hidden_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'report']
        verbose_name = "Reporte Oculto"
        verbose_name_plural = "Reportes Ocultos"
    
    def __str__(self):
        return f"{self.user.username} - {self.report.title}"


class Suggestion(models.Model):
    STATUS_CHOICES = [
        ('pending', '⏳ Pendiente'),
        ('in_progress', '🔄 En Proceso'),
        ('completed', '✅ Completada'),
        ('rejected', '❌ Rechazada'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='suggestions')
    username = models.CharField(max_length=150, verbose_name="Usuario")
    subject = models.CharField(max_length=200, verbose_name="Asunto")
    message = models.TextField(verbose_name="Mensaje")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="Estado")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Envío")
    admin_response = models.TextField(blank=True, verbose_name="Respuesta Admin")
    responded_at = models.DateTimeField(null=True, blank=True, verbose_name="Fecha Respuesta")
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Sugerencia"
        verbose_name_plural = "Sugerencias"
    
    def __str__(self):
        return f"{self.username} - {self.subject} ({self.created_at.strftime('%d/%m/%Y')})"


class ReportAccess(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='report_accesses')
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name='accesses')
    accessed_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-accessed_at']
        verbose_name = "Acceso a Reporte"
        verbose_name_plural = "Accesos a Reportes"
    
    def __str__(self):
        return f"{self.user.username} - {self.report.title} - {self.accessed_at.strftime('%d/%m/%Y %H:%M')}"

