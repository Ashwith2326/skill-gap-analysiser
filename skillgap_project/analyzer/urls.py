from django.urls import path
from . import views
from .views_fixed import manual_skill_gap

app_name = 'analyzer'

urlpatterns = [
    # Authentication
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    
    # Core Features
    path('dashboard/', views.dashboard, name='dashboard'),
    path('skills/', views.dashboard, name='skills'),  # Alias
    path('roles/', views.role_list, name='role_list'),
    path('select-role/', views.select_role, name='select_role'),
    path('save-skills/', views.save_skills, name='save_skills'),
    path('analyze-gap/<int:role_id>/', views.analyze_gap, name='analyze_gap'),
    
    # NEW: Career Gap Dashboard
    path('career-gap-dashboard/', views.career_gap_dashboard, name='career_gap_dashboard'),
    
    # Companies & Roles
    path('companies/', views.company_list, name='company_list'),
    path('companies/<int:company_id>/', views.company_detail, name='company_detail'),
    
    # Study Plans
    path('study-plans/', views.study_plans_list, name='study_plans_list'),
    path('study-plan/<int:plan_id>/', views.study_plan_detail, name='study_plan_detail'),
    path('create-study-plan/', views.create_study_plan, name='create_study_plan'),
    
    # Resume Analysis
    path('resume-upload/', views.resume_upload, name='resume_upload'),
    path('manual-resume-analysis/', views.manual_resume_analysis, name='manual_resume_analysis'),
    path('manual-skill-gap/', manual_skill_gap, name='manual_skill_gap'),
    path('resume-analysis/<int:resume_id>/', views.resume_analysis, name='resume_analysis'),
    
    # Analytics & Prediction

    path('placement-prediction/', views.placement_prediction, name='placement_prediction'),
    
    # Profile & History
    path('profile/', views.profile_update, name='profile'),
    path('skill-history/', views.skill_history, name='skill_history'),
    
    # Admin Panel (custom views - renamed to avoid Django admin conflict)
    # Django Admin: /admin/analyzer/company/ etc.
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-panel/companies/', views.manage_companies, name='manage_companies'),
    path('admin-panel/job-roles/', views.manage_job_roles, name='manage_job_roles'),
    path('admin-panel/skills/', views.manage_skills, name='manage_skills'),
    path('admin-panel/study-plans/', views.manage_study_plans, name='manage_study_plans'),
    path('admin-panel/students/', views.students_list, name='students_list'),
    path('admin-panel/resumes/', views.manage_resumes, name='manage_resumes'),
    path('admin-panel/industry-trends/', views.manage_industry_trends, name='manage_industry_trends'),
    
    # API Endpoints
    path('api/get-dsa-companies/', views.get_dsa_companies_api, name='get_dsa_companies_api'),
    path('api/company-analysis/<int:company_id>/', views.company_analysis_api, name='company_analysis_api'),
    path('api/role-skills/<int:role_id>/', views.get_role_skills_ajax, name='get_role_skills_ajax'),
    
    # Error handlers (optional)
    path('404/', views.error_404, name='error_404'),
    path('500/', views.error_500, name='error_500'),
]

