from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    path('applications/', views.application_list_view, name='application_list'),
    path('applications/create/', views.application_create_view, name='application_create'),
    path('applications/<int:pk>/', views.application_detail_view, name='application_detail'),
    path('applications/<int:pk>/edit/', views.application_edit_view, name='application_edit'),
    path('applications/<int:pk>/delete/', views.application_delete_view, name='application_delete'),
    
    path('applications/<int:app_pk>/interviews/add/', views.interview_create_view, name='interview_create'),
    path('interviews/<int:pk>/delete/', views.interview_delete_view, name='interview_delete'),

    path('applications/<int:pk>/ai-analysis/', views.ai_analysis_view, name='ai_analysis'),
]
