from django.core.management.base import BaseCommand
from portal.models import Report

class Command(BaseCommand):
    help = 'Carga los reportes iniciales en la base de datos'

    def handle(self, *args, **kwargs):
        reports_data = [
            # Análisis Jurídico
            {'report_id': 'costas', 'title': 'Reporte Costas Jurídico', 'description': 'Análisis desde el aplicativo de Costas', 'category': 'juridico', 'url': 'https://app.powerbi.com/view?r=eyJrIjoiMDMwZjQyODctOTU4OS00MzkwLWI4MDQtYzliZjE3Njc1NTRjIiwidCI6IjBmNjNhMzY0LWU3NWUtNDg4Zi05N2FhLTUwYzI0NzMyZjgyNSIsImMiOjR9', 'order': 1},
            {'report_id': 'productividad', 'title': 'Productividad Jurídico', 'description': 'Análisis Hora - Hora Abogados', 'category': 'juridico', 'url': 'https://app.powerbi.com/view?r=eyJrIjoiM2I0ZWE4NDQtOTllZS00YjA5LWEzNTItYTAzOTdlZDBlODVmIiwidCI6IjBmNjNhMzY0LWU3NWUtNDg4Zi05N2FhLTUwYzI0NzMyZjgyNSIsImMiOjR9', 'order': 2},
            {'report_id': 'cuartiles', 'title': 'Cuartiles CAC', 'description': 'Análisis productividad asesores', 'category': 'juridico', 'url': 'https://app.powerbi.com/view?r=eyJrIjoiNTM3NmRjODctMmYwZC00MzQ4LWEwOTEtMGVjNjM1MDhjZjY0IiwidCI6IjBmNjNhMzY0LWU3NWUtNDg4Zi05N2FhLTUwYzI0NzMyZjgyNSIsImMiOjR9', 'order': 3},
            
            # Telefonía
            {'report_id': 'tel_col', 'title': 'Telefónica Colombia', 'description': 'Análisis detallado campañas', 'category': 'telefonica', 'url': 'https://app.powerbi.com/view?r=eyJrIjoiYWU2OTJjNDItMzBmZi00N2ExLWJkMWYtYmE2YTEyNDljMmFiIiwidCI6IjBmNjNhMzY0LWU3NWUtNDg4Zi05N2FhLTUwYzI0NzMyZjgyNSIsImMiOjR9&disablecdnExpiration=1760562394', 'order': 1},
            {'report_id': 'tel_ecu', 'title': 'Telefónica Ecuador', 'description': 'Análisis de Ecuador', 'category': 'telefonica', 'url': 'https://app.powerbi.com/view?r=eyJrIjoiZDZmMWNkNWItMjA1Zi00MGEyLThiZDUtZTM5ZjZiOTAyMzM1IiwidCI6IjBmNjNhMzY0LWU3NWUtNDg4Zi05N2FhLTUwYzI0NzMyZjgyNSIsImMiOjR9&disablecdnExpiration=1760562288', 'order': 2},
            {'report_id': 'tel_uru', 'title': 'Telefónica Uruguay', 'description': 'Análisis de Uruguay', 'category': 'telefonica', 'url': 'https://app.powerbi.com/view?r=eyJrIjoiOWE2YmIwZGEtOWRjNi00ZTg1LWI2ZmYtM2I3OTNiMjU2YzIyIiwidCI6IjBmNjNhMzY0LWU3NWUtNDg4Zi05N2FhLTUwYzI0NzMyZjgyNSIsImMiOjR9', 'order': 3},
            
            # Operación CAC
            {'report_id': 'truora', 'title': 'Impacto Truora', 'description': 'Impacto de campañas desde Truora', 'category': 'operacion', 'url': 'https://app.powerbi.com/view?r=eyJrIjoiZDk5MzYzNDQtNWIwNC00ODM5LWI1ZjUtMDdlYTYzNjk4MWIyIiwidCI6IjBmNjNhMzY0LWU3NWUtNDg4Zi05N2FhLTUwYzI0NzMyZjgyNSIsImMiOjR9', 'order': 1},
            {'report_id': 'campeon', 'title': 'Campeón Retador', 'description': 'Indicadores competencia casas de cobranza', 'category': 'operacion', 'url': 'https://app.powerbi.com/view?r=eyJrIjoiOTEwMmE3ZjktZTk4Ny00ZTUyLTk3YWMtMDhiMGYxN2EwOTJlIiwidCI6IjBmNjNhMzY0LWU3NWUtNDg4Zi05N2FhLTUwYzI0NzMyZjgyNSIsImMiOjR9', 'order': 2},
            {'report_id': 'reestructura', 'title': 'Reporte Reestructuración', 'description': 'Mappeo 100% servidores CAC', 'category': 'operacion', 'url': 'https://app.powerbi.com/view?r=eyJrIjoiNjI0NDNhMzUtMTMxYS00YmIwLTk1YWMtNjU2MjkyOTcxOWM4IiwidCI6IjBmNjNhMzY0LWU3NWUtNDg4Zi05N2FhLTUwYzI0NzMyZjgyNSIsImMiOjR9', 'order': 3},
            
            # Davivienda
            {'report_id': 'mapa_calor', 'title': 'Mapa de Calor Davivienda', 'description': 'Gestión Davivienda a detalle', 'category': 'davivienda', 'url': 'https://app.powerbi.com/view?r=eyJrIjoiN2ZkMGQ3ODQtYzlkNC00ZjFhLThkZWUtNDQwOTc4YWI2YmFiIiwidCI6IjBmNjNhMzY0LWU3NWUtNDg4Zi05N2FhLTUwYzI0NzMyZjgyNSIsImMiOjR9', 'order': 1},
            {'report_id': 'davi_media', 'title': 'Davivienda Media Relacional', 'description': 'Reporte en construcción', 'category': 'davivienda', 'is_construction': True, 'order': 2},
            {'report_id': 'davi_dual', 'title': 'Davivienda Dual Relacional', 'description': 'Reporte en construcción', 'category': 'davivienda', 'is_construction': True, 'order': 3},
            {'report_id': 'prod_dual', 'title': 'Productividad Oficial Dual', 'description': 'Reporte en construcción', 'category': 'davivienda', 'is_construction': True, 'order': 4},
            {'report_id': 'prod_media', 'title': 'Productividad Oficial Media', 'description': 'Reporte en construcción', 'category': 'davivienda', 'is_construction': True, 'order': 5},
            
            # Monitoreo
            {'report_id': 'mon_asesores', 'title': 'Monitoreo Asesores', 'description': 'Reporte en construcción', 'category': 'monitoreo', 'is_construction': True, 'order': 1},
            {'report_id': 'tiempos', 'title': 'Tiempos Conexión', 'description': 'Reporte en construcción', 'category': 'monitoreo', 'is_construction': True, 'order': 2},
            {'report_id': 'ivr', 'title': 'Control IVR', 'description': 'Reporte en construcción', 'category': 'monitoreo', 'is_construction': True, 'order': 3},
            {'report_id': 'proveedores', 'title': 'Consumo Proveedores', 'description': 'Reporte en construcción', 'category': 'monitoreo', 'is_construction': True, 'order': 4},
            {'report_id': 'saem', 'title': 'Consumo SAEM', 'description': 'Reporte en construcción', 'category': 'monitoreo', 'is_construction': True, 'order': 5},
            {'report_id': 'calidad', 'title': 'Seguimiento Calidad', 'description': 'Reporte en construcción', 'category': 'monitoreo', 'is_construction': True, 'order': 6},
            {'report_id': 'demografia', 'title': 'Investigación Demográfica', 'description': 'Reporte en construcción', 'category': 'monitoreo', 'is_construction': True, 'order': 7},
        ]
        
        for report_data in reports_data:
            Report.objects.get_or_create(
                report_id=report_data['report_id'],
                defaults=report_data
            )
        
        self.stdout.write(self.style.SUCCESS(f'✅ Se cargaron {len(reports_data)} reportes exitosamente'))