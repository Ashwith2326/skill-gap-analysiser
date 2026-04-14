from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from django.shortcuts import get_object_or_404

from .forms import *
from .placement_predictor import PlacementPredictor
from .resume_analyzer import ResumeAnalyzer


from .models import (
    StudentProfile, Skill, Company, JobRole, 
    JobRoleSkill, StudentSkill, LearningResource, SkillGapAnalysis,
    StudyPlan, StudyPlanTask, ResumeUpload, CareerGapRecord, IndustryTrend
)
from .skills_analyzer import SkillGapAnalyzer
from .career_gap_calculator import CareerGapCalculator

def home(request):
    """Home page / landing page with project stats."""

    context = {
        'total_companies': Company.objects.count(),
        'total_jobs': JobRole.objects.count(),
        'total_skills': Skill.objects.count(),
    }
    return render(request, 'analyzer/home.html', context)

def role_list(request):
    """User view: List all job roles with company and skills."""
    job_roles = JobRole.objects.select_related('company').prefetch_related('required_skills__skill').all()
    context = {'job_roles': job_roles}
    return render(request, 'analyzer/role_list.html', context)

def register(request):
    """User registration view."""

    departments = [('cs', 'Computer Science'), ('it', 'IT'), ('ece', 'ECE'), ('me', 'Mechanical')]
    years = [('1', '1st Year'), ('2', '2nd Year'), ('3', '3rd Year'), ('4', 'Final Year')]
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
        else:
            user = User.objects.create_user(username=username, email=email, password=password)
            StudentProfile.objects.create(
                user=user,
                phone_number=request.POST.get('phone_number'),
                college_name=request.POST.get('college_name'),
                department=request.POST.get('department'),
                year=request.POST.get('year'),
                cgpa=float(request.POST.get('cgpa')),
            )
            messages.success(request, 'Account created successfully! Please login.')
            return redirect('analyzer:login')
        return render(request, 'analyzer/register.html', {'departments': departments, 'years': years})
    return render(request, 'analyzer/register.html', {'departments': departments, 'years': years})

def user_login(request):
    """User login view."""

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('analyzer:dashboard')
        messages.error(request, 'Invalid login credentials.')
    return render(request, 'analyzer/login.html')

def user_logout(request):
    """User logout view with logging."""

    from .models import LogEntry
    from django.contrib.auth.models import User
    
    # Create logout log
    LogEntry.objects.create(
        user=request.user,
        action='logout',
        ip_address=request.META.get('REMOTE_ADDR'),
        user_agent=request.META.get('HTTP_USER_AGENT', '')
    )
    
    logout(request)
    return redirect('analyzer:register')

@login_required(login_url='analyzer:login')
def dashboard(request):
    """Student dashboard - skill selection."""

    student_profile = StudentProfile.objects.get(user=request.user)
    skills = Skill.objects.all()
    
    # Group skills by category
    skills_by_category = {}
    for skill in skills:
        cat = skills_by_category.setdefault(skill.category, [])
        cat.append(skill)
    
    student_skills = list(StudentSkill.objects.filter(student=student_profile).values_list('skill_id', flat=True))
    
    proficiency_choices = [('Basic', 'Basic'), ('Intermediate', 'Intermediate'), ('Expert', 'Expert')]
    dsa_languages = ['Python', 'Java', 'C++', 'JavaScript']
    
    context = {
        'student': student_profile,
        'skills_by_category': skills_by_category,
        'student_skills': student_skills,
        'proficiency_choices': proficiency_choices,
        'dsa_languages': dsa_languages,
    }
    return render(request, 'analyzer/dashboard.html', context)

@login_required(login_url='analyzer:login')
def save_skills(request):
    student_profile = StudentProfile.objects.get(user=request.user)
    
    if request.method == 'POST':
        # Delete old skills for this student (full replace)
        StudentSkill.objects.filter(student=student_profile).delete()
        
        # Handle pre-defined skills
        selected_skills = request.POST.getlist('skills')
        for skill_id in selected_skills:
            proficiency = request.POST.get(f'proficiency_{skill_id}')
            dsa_lang = request.POST.get(f'dsa_language_{skill_id}')
            if proficiency:
                StudentSkill.objects.create(
                    student=student_profile,
                    skill_id=skill_id,
                    proficiency_level=proficiency,
                    dsa_language=dsa_lang or None
                )
        
        # Handle custom skills
        custom_skills = request.POST.getlist('custom_skills')
        for custom_name in custom_skills:
            if custom_name.strip():
                StudentSkill.objects.create(
                    student=student_profile,
                    custom_skill_name=custom_name.strip(),
                    proficiency_level=request.POST.get('custom_proficiency', 'Intermediate')
                )
        
        messages.success(request, f'Skills saved! Added {len(selected_skills)} skills.')
        
        action = request.POST.get('action', '')
        if action == 'save_continue':
            return redirect('analyzer:select_role')
        elif action == 'save_show_roles':
            return redirect('analyzer:company_list')
        else:
            return redirect('analyzer:dashboard')
    
    return redirect('analyzer:dashboard')

@login_required(login_url='analyzer:login')
def career_gap_dashboard(request):
    """Dedicated Career Gap Analysis Dashboard."""

    try:
        student_profile = StudentProfile.objects.get(user=request.user)
    except StudentProfile.DoesNotExist:
        messages.error(request, 'Student profile not found!')
        return redirect('analyzer:dashboard')

    career_gap_record, created = CareerGapRecord.objects.get_or_create(
        student=student_profile,
        defaults={'graduation_year': student_profile.graduation_year}
    )

    calculator = CareerGapCalculator(student_profile)
    gap_report = calculator.generate_career_gap_report()

    evolution = gap_report.get('skill_evolution', {})
    chart_data = {
        'grad_year_skills': len(IndustryTrend.objects.filter(year=gap_report.get('graduation_year', 2024))),
        'current_skills': len(IndustryTrend.objects.filter(year=gap_report.get('current_year', 2026))),
        'new_skills': len(evolution.get('new_emerging_skills', [])),
        'declined_skills': len(evolution.get('declining_skills', [])),
        'emerging_skills_list': evolution.get('new_emerging_skills', []),
        'declining_skills_list': evolution.get('declining_skills', [])
    }

    context = {
        'student': student_profile,
        'career_record': career_gap_record,
        'gap_report': gap_report,
        'structured_report': gap_report,  # Full new structure
        'chart_data': chart_data,
        'current_year': timezone.now().year,
        'risk_level': gap_report.get('risk_assessment', {}).get('level', 'UNKNOWN'),
        'career_stage': gap_report.get('career_stage', 'UNKNOWN'),
        'degradation_pct': round(gap_report.get('estimated_skill_degradation', 0), 1),
        'recommendations': gap_report.get('recommendations', []),
        'readiness_score': gap_report.get('readiness_score', 0),
        'recommended_path': gap_report.get('recommended_path', '')
    }

    return render(request, 'analyzer/career_gap_dashboard.html', context)

# Minimal stubs for other URLs
def select_role(request):
    companies = Company.objects.prefetch_related('job_roles').all()
    
    company_type_form = CompanyTypeForm(request.POST or None)
    
    if request.method == 'POST':
        job_role_id = request.POST.get('job_role')
        if company_type_form.is_valid() and job_role_id:
            request.session['selected_company_type'] = company_type_form.cleaned_data['company_type']
            messages.success(request, 'Starting detailed career analysis...')
            return redirect('analyzer:analyze_gap', role_id=job_role_id)
        else:
            messages.error(request, 'Please select both role and company type.')
    
    context = {
        'companies': companies,
        'company_type_form': company_type_form
    }
    return render(request, 'analyzer/select_role.html', context)


@login_required(login_url='analyzer:login')
def analyze_gap(request, role_id):
    student_profile = StudentProfile.objects.get(user=request.user)
    job_role = get_object_or_404(JobRole, id=role_id)
    
    company_type = request.session.get('selected_company_type')
    
    analyzer = SkillGapAnalyzer(student_profile, job_role, company_type=company_type)
    analysis = analyzer.analyze()
    
    # Legacy compatibility
    analysis['min_eligibility_score'] = job_role.minimum_eligibility_score or job_role.company.minimum_eligibility_score or 70
    analysis['eligible'] = (analysis.get('placement_readiness', 0) >= analysis['min_eligibility_score'])
    analysis['eligibility_status'] = 'Eligible' if analysis['eligible'] else 'Below Threshold'
    
    context = {
        'analysis': analysis,
        'job_role': job_role,
        'company': job_role.company,
        'company_type': company_type,
        'min_score': analysis['min_eligibility_score']
    }
    
    return render(request, 'analyzer/result.html', context)


def company_list(request):
    from django.core.paginator import Paginator
    companies_qs = Company.objects.prefetch_related('job_roles').all()
    paginator = Paginator(companies_qs, 8)  # 8 companies per page
    page_number = request.GET.get('page')
    companies = paginator.get_page(page_number)
    context = {'companies': companies}
    return render(request, 'analyzer/company_list.html', context)

def company_detail(request, company_id):
    company = get_object_or_404(Company, id=company_id)
    return render(request, 'analyzer/company_detail.html', {'company': company})

from django.utils import timezone
from datetime import timedelta
from .forms import CreateStudyPlanForm

@login_required(login_url='analyzer:login')
def study_plans_list(request):
    student_profile = StudentProfile.objects.get(user=request.user)
    all_plans = StudyPlan.objects.filter(student=student_profile).select_related('skill').prefetch_related('tasks').order_by('-created_at')
    
    active_plans = [p for p in all_plans if p.status == 'ACTIVE']
    completed_plans = [p for p in all_plans if p.status == 'COMPLETED']
    
    total_plans = len(all_plans)
    active_count = len(active_plans)
    completed_count = len(completed_plans)
    
    # Avg progress
    avg_progress = sum(p.progress_percentage for p in all_plans) / max(1, total_plans) if total_plans else 0
    
    context = {
        'all_plans': all_plans,
        'active_plans': active_plans,
        'completed_plans': completed_plans,
        'total_plans': total_plans,
        'active_count': active_count,
        'completed_count': completed_count,
    }
    return render(request, 'analyzer/study_plans_list.html', context)

@login_required(login_url='analyzer:login')
def create_study_plan(request):
    if request.method == 'POST':
        form = CreateStudyPlanForm(request.POST)
        if form.is_valid():
            skill_name = form.cleaned_data['skill_name'].strip()
            duration_days = form.cleaned_data['duration_days']
            
            # Create or get skill
            skill, created = Skill.objects.get_or_create(
                name=skill_name,
                defaults={'category': 'Other', 'description': f'Skill: {skill_name}', 'difficulty_level': 'Intermediate'}
            )
            
            # Create study plan
            student_profile = StudentProfile.objects.get(user=request.user)
            plan = StudyPlan.objects.create(
                student=student_profile,
                skill=skill,
                duration_days=duration_days,
                target_proficiency='Intermediate',
                status='ACTIVE'
            )
            plan.started_at = timezone.now()
            plan.save()
            
            # Generate daily tasks
            stages = ['Introduction', 'Basics', 'Practice Problems', 'Intermediate Concepts', 'Projects', 'Advanced Topics', 'Review & Optimization']
            for day in range(1, duration_days + 1):
                stage_idx = (day - 1) % len(stages)
                stage = stages[stage_idx]
                
                task_title = f"Day {day}: {stage} - {skill_name}"
                task_desc = f"""
**Day {day} Focus:** {stage.lower()} of {skill_name}.

**Objectives:**
- Understand core concepts of {stage.lower()}
- Complete practical exercises
- Estimated time: 2-3 hours

**Resources:** Search '{skill_name} {stage.lower()}' on YouTube/GeeksforGeeks/Udemy
"""
                
                StudyPlanTask.objects.create(
                    plan=plan,
                    day_number=day,
                    title=task_title,
                    description=task_desc,
                    estimated_hours=2.5,
                    learning_resource=None  # Can be enhanced later
                )
            
            messages.success(request, f'Created {duration_days}-day study plan for "{skill_name}"! 🎉')
            return redirect('analyzer:study_plan_detail', plan_id=plan.id)
        else:
            messages.error(request, 'Please fix form errors.')
    
    form = CreateStudyPlanForm()
    return render(request, 'analyzer/study_plans_list.html', {'form': form})

@login_required(login_url='analyzer:login')
def study_plan_detail(request, plan_id):
    plan = get_object_or_404(StudyPlan, id=plan_id, student__user=request.user)
    tasks = plan.tasks.all()
    
    if request.method == 'POST':
        task_id = request.POST.get('task_id')
        if task_id:
            task = get_object_or_404(StudyPlanTask, id=task_id, plan=plan)
            if not task.completed:
                task.completed = True
                task.completed_at = timezone.now()
                task.save()
                messages.success(request, f'Marked Day {task.day_number} as complete! ✅')
            return redirect('analyzer:study_plan_detail', plan_id=plan.id)
    
    total_tasks = tasks.count()
    completed_tasks = tasks.filter(completed=True).count()
    progress = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
    days_remaining = plan.days_remaining
    
    context = {
        'plan': plan,
        'tasks': tasks,
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'progress': progress,
        'days_remaining': days_remaining,
    }
    return render(request, 'analyzer/study_plan_detail.html', context)

from .resume_analyzer import ResumeAnalyzer
from .forms import ManualResumeAnalysisForm

@login_required(login_url='analyzer:login')
def resume_upload(request):
    student_profile = StudentProfile.objects.get(user=request.user)
    
    if request.method == 'POST':
        form = ResumeUploadForm(request.POST, request.FILES)
        if form.is_valid():
            resume = form.save(commit=False)
            resume.student = student_profile
            resume.save()
            
            # Analyze immediately
            try:
                analyzer = ResumeAnalyzer(resume)
                analyzer.extract_and_analyze()
                messages.success(request, 'Resume uploaded and analyzed successfully!')
            except Exception as e:
                messages.error(request, f'Analysis failed: {str(e)}')
            
            return redirect('analyzer:resume_analysis', resume_id=resume.id)
        else:
            messages.error(request, 'Please fix form errors.')
    
    form = ResumeUploadForm()
    previous_resumes = ResumeUpload.objects.filter(student=student_profile).select_related('student').order_by('-upload_date')[:5]
    
    context = {
        'form': form,
        'previous_resumes': previous_resumes,
    }
    return render(request, 'analyzer/resume_upload.html', context)

@login_required(login_url='analyzer:login')
def manual_resume_analysis(request):
    student_profile = StudentProfile.objects.get(user=request.user)
    
    if request.method == 'POST':
        form = ManualResumeAnalysisForm(request.POST)
        if form.is_valid():
            # Create mock resume for analysis (no file needed)
            resume = ResumeUpload.objects.create(
                student=student_profile,
                extracted_text=form.cleaned_data['resume_text'][:5000],  # Truncate if too long
            )
            
            # Manual analysis
            try:
                analyzer = ResumeAnalyzer(resume)
                skills_list = [s.strip() for s in form.cleaned_data['skills'].split(',')]
                analyzer.analyze_manual(
                    resume_text=form.cleaned_data['resume_text'],
                    grad_year=form.cleaned_data['graduation_year'],
                    curr_year=form.cleaned_data['current_year'],
                    skills_str=form.cleaned_data['skills'],
                    degree=form.cleaned_data['degree'],
                    projects_str=form.cleaned_data['projects'],
                    experience_str=form.cleaned_data['experience']
                )
                messages.success(request, 'Manual analysis complete!')
                return redirect('analyzer:resume_analysis', resume_id=resume.id)
            except Exception as e:
                messages.error(request, f'Analysis failed: {str(e)}')
                resume.delete()
    else:
        form = ManualResumeAnalysisForm(initial={
            'graduation_year': student_profile.graduation_year,
            'current_year': datetime.now().year,
            'degree': f"B.Tech {student_profile.department}"
        })
    
    context = {'form': form}
    return render(request, 'analyzer/manual_resume_analysis.html', context)

@login_required(login_url='analyzer:login')
def resume_analysis(request, resume_id):
    student_profile = StudentProfile.objects.get(user=request.user)
    resume = get_object_or_404(ResumeUpload, id=resume_id, student=student_profile)
    
    if not resume.processed:
        messages.warning(request, 'Resume still processing...')
        context = {'resume': resume}
        return render(request, 'analyzer/resume_analysis.html', context)
    
    # Use new structured review (works for both PDF/manual)
    analyzer = ResumeAnalyzer(resume)
    review_data = analyzer.get_review_data()
    
    # Legacy metrics for compatibility
    extracted_skills = resume.extracted_skills_json or {}
    num_skills = len(extracted_skills)
    matched_skills = []
    for skill_name, confidence in list(extracted_skills.items())[:12]:
        skill_obj = Skill.objects.filter(name__iexact=skill_name).first()
        matched_skills.append({
            'skill_text': skill_name,
            'skill': skill_obj,
            'matched': bool(skill_obj),
            'confidence': confidence * 100,
        })
    
    context = {
        'resume': resume,
        'review_data': review_data,
        'matched_skills': matched_skills,
        'num_skills': num_skills,
        'detected_field': review_data.get('detected_field', 'Unknown'),
        'is_manual': not bool(resume.resume_file.name),  # Flag for manual
    }
    return render(request, 'analyzer/resume_analysis.html', context)




@login_required(login_url='analyzer:login')
def placement_prediction(request):
    """
    Placement probability prediction using manual skills input and resume analysis.
    Uses PlacementPredictor with merged skills from inputs.
    """
    try:
        student = StudentProfile.objects.get(user=request.user)
    except StudentProfile.DoesNotExist:
        messages.error(request, 'Student profile not found. Please update your profile.')
        return redirect('analyzer:profile')
    
    form = PlacementInputForm(request.POST or None, request.FILES or None)
    prediction = None
    
    if request.method == 'POST' and form.is_valid():
        try:
            manual_skills_str = form.cleaned_data['manual_skills'].strip()
            resume_text = form.cleaned_data['resume_text'].strip()
            resume_file = form.cleaned_data['resume_file']
            
            # Create temp resume record for analysis
            temp_resume = ResumeUpload.objects.create(
                student=student,
                extracted_text=resume_text if resume_text else '',
                resume_file=resume_file if resume_file else None
            )
            
            # Extract skills from resume if provided
            resume_skills = {}
            if resume_text or resume_file:
                analyzer = ResumeAnalyzer(temp_resume)
                if resume_text:
                    analyzer.resume.extracted_text = resume_text
                    analyzer._extract_skills_from_text()
                else:
                    analyzer.extract_and_analyze()
                resume_skills = analyzer.skill_matches or {}
            
            # Parse manual skills
            manual_skills_list = [s.strip() for s in manual_skills_str.split(',') if s.strip()]
            
            # Mock analysis_result with readiness from skills count (predictor uses student data + readiness)
            # Simple: more skills → higher readiness (0-100)
            total_input_skills = len(resume_skills) + len(manual_skills_list)
            readiness = min(100, 20 + total_input_skills * 5)  # Cap at 100, base 20 + 5 per skill
            
            # Create predictor with analysis
            predictor = PlacementPredictor(student, analysis_result={'placement_readiness': readiness})
            prediction = predictor.calculate_placement_probability()
            
            # Cleanup temp resume
            temp_resume.delete()
            
            messages.success(request, f'Prediction calculated: {prediction["probability_percentage"]}%')
            
        except Exception as e:
            messages.error(request, f'Prediction failed: {str(e)}')
            prediction = None
    
    # Additional context
    total_skills = StudentSkill.objects.filter(student=student).count()
    completed_plans = StudyPlan.objects.filter(student=student, status='COMPLETED').count()
    
    stroke_dasharray = 0
    if prediction:
        placement_probability = prediction.get('placement_probability', 0)
        # Convert probability [0-100] to SVG circumference [0-565]
        stroke_dasharray = min(max(float(placement_probability) * 5.65, 0), 565)

    context = {
        'form': form,
        'prediction': prediction,
        'student': student,
        'total_skills': total_skills,
        'completed_plans': completed_plans,
        'student_cgpa': student.cgpa,
        'student_year': student.year,
        'stroke_dasharray': stroke_dasharray,
    }
    
    return render(request, 'analyzer/placement_prediction.html', context)




@login_required(login_url='analyzer:login')
def profile_update(request):
    student_profile = StudentProfile.objects.get(user=request.user)
    
    if request.method == 'POST':
        form = StudentProfileForm(request.POST, instance=student_profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('analyzer:profile')
    else:
        form = StudentProfileForm(instance=student_profile)
    
    context = {'form': form}
    return render(request, 'analyzer/profile.html', context)

def profile_view(request):
    return redirect('analyzer:profile_update')

def skill_history(request):
    return render(request, 'analyzer/skill_history.html')

def admin_dashboard(request):
    from .models import StudentProfile, SkillGapAnalysis
    
    total_students = StudentProfile.objects.count()
    total_companies = Company.objects.count()
    total_jobs = JobRole.objects.count()
    total_skills = Skill.objects.count()
    total_analyses = SkillGapAnalysis.objects.count()
    
    recent_students = StudentProfile.objects.select_related('user').order_by('-created_at')[:5]
    recent_analyses = SkillGapAnalysis.objects.select_related('student__user', 'job_role').order_by('-analyzed_on')[:5]
    
    context = {
        'total_students': total_students,
        'total_companies': total_companies,
        'total_jobs': total_jobs,
        'total_skills': total_skills,
        'total_analyses': total_analyses,
        'recent_students': recent_students,
        'recent_analyses': recent_analyses,
    }
    return render(request, 'analyzer/admin_dashboard.html', context)

@staff_member_required(login_url='analyzer:login')
def manage_companies(request):
    from .models import Company
    from .forms import CompanyForm
    
    company_to_edit = None
    edit_mode = False
    
    if request.method == 'GET' and 'edit_id' in request.GET:
        edit_id = request.GET.get('edit_id')
        company_to_edit = get_object_or_404(Company, id=edit_id)
        form = CompanyForm(instance=company_to_edit)
        edit_mode = True
    else:
        form = CompanyForm()

    
    if request.method == 'POST':
        action = request.POST.get('action')
        company_name = ''
        
        if action in ['add', 'edit']:
            if edit_mode and company_to_edit:
                form = CompanyForm(request.POST, instance=company_to_edit)
            else:
                form = CompanyForm(request.POST)
            
            if form.is_valid():
                company = form.save()
                company_name = company.name
                if action == 'add':
                    messages.success(request, f'Company \"{company_name}\" added successfully!')
                else:
                    messages.success(request, f'Company \"{company_name}\" updated successfully!')
                form = CompanyForm()  # Reset form
                edit_mode = False
            else:
                messages.error(request, 'Please fix form errors.')
        elif action == 'delete':
            company_id = request.POST.get('company_id')
            company = get_object_or_404(Company, id=company_id)
            company_name = company.name
            company.delete()
            messages.success(request, f'Company \"{company_name}\" deleted successfully!')
    
    companies = Company.objects.all()
    
    context = {
        'companies': companies,
        'form': form,
        'company_to_edit': company_to_edit,
        'edit_mode': edit_mode,
    }
    return render(request, 'analyzer/manage_companies.html', context)

@staff_member_required(login_url='analyzer:login')
def manage_job_roles(request):
    from .models import JobRole, Company
    from .forms import JobRoleForm
    
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'add':
            form = JobRoleForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Job Role added successfully!')
            else:
                messages.error(request, 'Please fix form errors.')
        elif action == 'delete':
            role_id = request.POST.get('role_id')
            role = get_object_or_404(JobRole, id=role_id)
            role.delete()
            messages.success(request, 'Job Role deleted successfully!')
    
    companies = Company.objects.all()
    job_roles = JobRole.objects.select_related('company').prefetch_related('required_skills__skill').all()
    
    context = {
        'companies': companies,
        'job_roles': job_roles,
    }
    return render(request, 'analyzer/manage_job_roles.html', context)

@staff_member_required(login_url='analyzer:login')
def manage_skills(request):
    from .models import Skill
    
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'add':
            form = SkillForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Skill added successfully!')
            else:
                messages.error(request, 'Please fix form errors.')
        elif action == 'delete':
            skill_id = request.POST.get('skill_id')
            skill = get_object_or_404(Skill, id=skill_id)
            skill.delete()
            messages.success(request, 'Skill deleted successfully!')
    
    skills = Skill.objects.all()
    categories = Skill.CATEGORY_CHOICES
    
    context = {
        'skills': skills,
        'categories': categories,
    }
    return render(request, 'analyzer/manage_skills.html', context)

@staff_member_required(login_url='analyzer:login')
def manage_study_plans(request):
    from .models import StudyPlan, Skill
    from .forms import StudyPlanForm
    
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'add':
            form = StudyPlanForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Study Plan added successfully!')
            else:
                messages.error(request, 'Please fix form errors.')
        elif action == 'delete':
            plan_id = request.POST.get('plan_id')
            plan = get_object_or_404(StudyPlan, id=plan_id)
            plan.delete()
            messages.success(request, 'Study Plan deleted successfully!')
    
    skills = Skill.objects.all()
    study_plans = StudyPlan.objects.select_related('skill', 'student').all()
    
    context = {
        'skills': skills,
        'study_plans': study_plans,
    }
    return render(request, 'analyzer/manage_study_plans.html', context)

@staff_member_required(login_url='analyzer:login')
def students_list(request):
    """List all students (admin only)"""
    
    students = StudentProfile.objects.select_related('user').all().order_by('-created_at')
    
    context = {
        'students': students,
    }
    return render(request, 'analyzer/students_list.html', context)

def manage_resumes(request):
    return render(request, 'analyzer/manage_resumes.html')

def manage_industry_trends(request):
    return render(request, 'analyzer/manage_industry_trends.html')

def get_dsa_companies_api(request):
    return JsonResponse({'companies': []})

def company_analysis_api(request, company_id):
    return JsonResponse({'analysis': {}})

def get_role_skills_ajax(request, role_id):
    """
    AJAX endpoint to get required skills for a job role (no login required).
    Used for preview modals.
    """
    try:
        role = get_object_or_404(
            JobRole.objects.prefetch_related('required_skills__skill'), 
            id=role_id
        )
        skills = []
        for jr_skill in role.required_skills.all():
            skills.append({
                'id': jr_skill.skill.id,
                'name': jr_skill.skill.name,
                'category': jr_skill.skill.category,
                'proficiency': jr_skill.proficiency_level,
                'mandatory': jr_skill.is_mandatory,
                'description': (jr_skill.skill.description[:100] + '...') if len(jr_skill.skill.description) > 100 else jr_skill.skill.description
            })
        return JsonResponse({
            'success': True,
            'skills': skills, 
            'role_title': role.title,
            'total': len(skills),
            'company': role.company.name
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)

def error_404(request):
    return render(request, 'analyzer/result.html', {'error': 'Page not found'})

def error_500(request):
    return render(request, 'analyzer/result.html', {'error': 'Server error'})

