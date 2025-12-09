from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('logout/', views.logout_view, name='logout'),
    path('api/toggle-report/', views.toggle_report_visibility, name='toggle_report'),
    path('api/submit-suggestion/', views.submit_suggestion, name='submit_suggestion'),
    path('api/track-report/', views.track_report_access, name='track_report'),
    path('api/login_history/', views.login_history_api, name='login_history_api'),
    path('api/reports/', views.api_reports, name='api_reports'),
    path('api/suggestions/', views.api_suggestions, name='api_suggestions'),
     path('api/report_access/', views.api_report_access, name='api_report_access'),
    path('api/user_profiles/', views.api_user_profiles, name='api_user_profiles'), 
    
]

