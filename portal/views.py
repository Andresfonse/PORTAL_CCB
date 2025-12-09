from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.utils import timezone
from .models import Report, UserProfile, HiddenReport, LoginHistory, Suggestion, ReportAccess
import json
from django.http import JsonResponse
from .models import LoginHistory



SECURITY_PROFILES = {
    "Deavila747": {"password": "Deavila747", "role": "admin"},
    "Telefonica": {"password": "Tel2025*", "role": "telefonica"},
    "Juridico": {"password": "Jur2025*", "role": "juridico"},
    "Davivienda": {"password": "Davi2025*", "role": "davivienda"},
    "Operaciones": {"password": "Op2025*", "role": "operaciones"},
    "Consulta": {"password": "Consulta2025", "role": "consulta"},
    "jjyara@abogadoscac.com.co": {"password": "jjyara@abogadoscac.com.co", "role": "admin"},
}

ROLE_VISIBILITY = {
    "admin": ["juridico", "telefonica", "operacion", "davivienda", "monitoreo"],
    "telefonica": ["telefonica"],
    "juridico": ["juridico"],
    "davivienda": ["davivienda"],
    "operaciones": ["operacion", "monitoreo"],
    "consulta": ["juridico", "telefonica", "operacion"],
}


def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()

        # 1️⃣ Verificar si existe en SECURITY_PROFILES
        if username in SECURITY_PROFILES:
            profile = SECURITY_PROFILES[username]
            if profile['password'] == password:
                user, created = User.objects.get_or_create(username=username)
                if created:
                    user.set_password(password)
                    user.save()

                user_profile, _ = UserProfile.objects.get_or_create(user=user)
                user_profile.role = profile['role']
                user_profile.save()

                # Registrar login exitoso
                LoginHistory.objects.create(
                    user=user,
                    username=username,
                    ip_address=get_client_ip(request),
                    user_agent=request.META.get('HTTP_USER_AGENT', '')[:500],
                    success=True
                )

                login(request, user)
                return redirect('dashboard')

        # 2️⃣ Si no está en SECURITY_PROFILES, intentar login normal de Django
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)

            LoginHistory.objects.create(
                user=user,
                username=username,
                ip_address=get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', '')[:500],
                success=True
            )

            return redirect('dashboard')

        # 3️⃣ Registrar intento fallido
        LoginHistory.objects.create(
            user=None,
            username=username,
            ip_address=get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', '')[:500],
            success=False
        )

        messages.error(request, 'Usuario o contraseña incorrectos')

    return render(request, 'portal/login.html')



@login_required
def dashboard_view(request):
    try:
        user_profile = UserProfile.objects.get(user=request.user)
        user_role = user_profile.role
    except UserProfile.DoesNotExist:
        user_role = 'consulta'
    
    visible_categories = ROLE_VISIBILITY.get(user_role, [])
    
    reports = Report.objects.filter(
        category__in=visible_categories,
        is_visible=True
    )
    
    hidden_report_ids = []
    if user_role == 'admin':
        hidden_reports = HiddenReport.objects.filter(user=request.user)
        hidden_report_ids = list(hidden_reports.values_list('report_id', flat=True))
    
    reports_by_category = {}
    for report in reports:
        category_display = report.get_category_display()
        if category_display not in reports_by_category:
            reports_by_category[category_display] = []
        
        report.is_hidden = report.id in hidden_report_ids
        reports_by_category[category_display].append(report)
    
    # Obtener último acceso
    last_login = LoginHistory.objects.filter(
        user=request.user,
        success=True
    ).exclude(id=LoginHistory.objects.filter(user=request.user).first().id if LoginHistory.objects.filter(user=request.user).exists() else None).first()
    
    context = {
        'user_role': user_role,
        'is_admin': user_role == 'admin',
        'reports_by_category': reports_by_category,
        'all_reports': reports if user_role == 'admin' else None,
        'last_login': last_login,
    }
    
    return render(request, 'portal/dashboard.html', context)


@login_required
def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
@require_POST
def toggle_report_visibility(request):
    try:
        user_profile = UserProfile.objects.get(user=request.user)
        if user_profile.role != 'admin':
            return JsonResponse({'success': False, 'error': 'No autorizado'})
    except UserProfile.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Perfil no encontrado'})
    
    data = json.loads(request.body)
    report_id = data.get('report_id')
    
    try:
        report = Report.objects.get(id=report_id)
        hidden_report, created = HiddenReport.objects.get_or_create(
            user=request.user,
            report=report
        )
        
        if not created:
            hidden_report.delete()
            is_visible = True
        else:
            is_visible = False
        
        return JsonResponse({
            'success': True,
            'is_visible': is_visible
        })
    except Report.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Reporte no encontrado'})


@login_required
@require_POST
def submit_suggestion(request):
    data = json.loads(request.body)
    subject = data.get('subject', '').strip()
    message = data.get('message', '').strip()
    
    if not subject or not message:
        return JsonResponse({'success': False, 'error': 'Campos requeridos'})
    
    suggestion = Suggestion.objects.create(
        user=request.user,
        username=request.user.username,
        subject=subject,
        message=message
    )
    
    return JsonResponse({
        'success': True,
        'message': 'Sugerencia enviada correctamente'
    })


@login_required
@require_POST
def track_report_access(request):
    data = json.loads(request.body)
    report_id = data.get('report_id')
    
    try:
        report = Report.objects.get(id=report_id)
        ReportAccess.objects.create(
            user=request.user,
            report=report
        )
        return JsonResponse({'success': True})
    except Report.DoesNotExist:
        return JsonResponse({'success': False})




def login_history_api(request):
    data = list(LoginHistory.objects.values(
        'id', 'username', 'ip_address', 'user_agent', 'success', 'login_time'
    ))
    return JsonResponse(data, safe=False)


# --- Endpoint de Reportes ---
@login_required
def api_reports(request):
    reports = Report.objects.all().values('is_construction', 'title', 'category', 'is_visible', 'order')
    return JsonResponse(list(reports), safe=False)

# --- Endpoint de Sugerencias ---
@login_required
def api_suggestions(request):
    suggestions = Suggestion.objects.all().values('id', 'username', 'subject', 'message')
    return JsonResponse(list(suggestions), safe=False)




# --- Endpoint de Accesos a Reportes ---

def api_report_access(request):
    """Devuelve los accesos a reportes por usuario."""
    accesses = ReportAccess.objects.select_related('user', 'report').order_by('-accessed_at')

    data = [
        {
            'id': a.id,
            'user': a.user.username if a.user else None,
            'report': a.report.title if a.report else None,
            'report_id': a.report.report_id if a.report else None,
            'category': a.report.category if a.report else None,
            'accessed_at': a.accessed_at,
        }
        for a in accesses
    ]
    return JsonResponse(data, safe=False)

# --- Endpoint de Perfiles de Usuario ---
@login_required
def api_user_profiles(request):
    profiles = UserProfile.objects.select_related('user').values(
        'id',
        'user__username',
        'role'
    )
    return JsonResponse(list(profiles), safe=False)

