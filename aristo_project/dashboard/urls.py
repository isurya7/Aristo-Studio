from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.dashboard_login, name='dashboard_login'),
    path('logout/', views.dashboard_logout, name='dashboard_logout'),
    path('', views.dashboard_home, name='dashboard_home'),
    path('leads/', views.leads_list, name='leads_list'),
    path('leads/<int:id>/', views.lead_detail, name='lead_detail'),
    path('applications/', views.applications_list, name='applications_list'),
    path('applications/<int:id>/', views.application_detail, name='application_detail'),
    path('applications/<int:id>/download/', views.download_resume, name='download_resume'),
    path('projects/', views.projects_manage, name='projects_manage'),
    path('blog/', views.blog_manage, name='blog_manage'),
    path('analytics/', views.analytics_dashboard, name='analytics_dashboard'),
    path('analytics/data/<str:period>/', views.analytics_data, name='analytics_data'),
    path('analytics/realtime/', views.analytics_realtime, name='analytics_realtime'),
    path('analytics/export/<str:format>/', views.analytics_export, name='analytics_export'),
    path('notifications/', views.get_notifications, name='get_notifications'),  # Changed name here
]