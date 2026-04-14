from django import forms
from .models import Company, JobRole, JobRoleSkill, Skill, StudyPlan, StudentSkill, StudentProfile, ResumeUpload
from datetime import datetime


class CompanyForm(forms.ModelForm):
    class Meta:
        model = Company
        fields = ['name', 'code', 'description', 'website', 'headquarters', 'established_year', 'minimum_eligibility_score']


class JobRoleForm(forms.ModelForm):
    class Meta:
        model = JobRole
        fields = ['company', 'title', 'description', 'required_experience', 'salary_range', 'minimum_eligibility_score']


class JobRoleSkillForm(forms.ModelForm):
    class Meta:
        model = JobRoleSkill
        fields = ['job_role', 'skill', 'proficiency_level', 'is_mandatory']


class SkillForm(forms.ModelForm):
    class Meta:
        model = Skill
        fields = ['name', 'category', 'difficulty_level', 'description']


class StudyPlanForm(forms.ModelForm):
    class Meta:
        model = StudyPlan
        fields = ['skill', 'duration_days']
        widgets = {
            'skill': forms.Select(),
        }

class StudentSkillForm(forms.ModelForm):
    class Meta:
        model = StudentSkill
        fields = ['skill', 'proficiency_level', 'dsa_language']
        widgets = {
            'skill': forms.Select(attrs={'class': 'form-control'}),
            'proficiency_level': forms.Select(attrs={'class': 'form-control'}),
            'dsa_language': forms.Select(attrs={'class': 'form-control'}),
        }

class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = StudentProfile
        fields = ['phone_number', 'college_name', 'department', 'year', 'cgpa', 'graduation_year', 'industry_preference']
        widgets = {
            'cgpa': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'min': '0', 'max': '10'}),
            'graduation_year': forms.NumberInput(attrs={'class': 'form-control', 'min': '2010', 'max': '2030'}),
        }


class CreateStudyPlanForm(forms.Form):
    skill_name = forms.CharField(
        max_length=100,
        label="What do you want to learn?",
        widget=forms.TextInput(attrs={
            'class': 'form-control', 
            'placeholder': 'e.g., React.js, Docker, AWS, Data Structures...'
        })
    )
    duration_days = forms.IntegerField(
        label="In how many days?",
        min_value=1, 
        max_value=90,
        widget=forms.NumberInput(attrs={
            'class': 'form-control', 
            'placeholder': '7, 14, 30, 60...'
        })
    )

class ResumeUploadForm(forms.ModelForm):
    class Meta:
        model = ResumeUpload
        fields = ['resume_file']
        widgets = {
            'resume_file': forms.FileInput(attrs={
                'accept': '.pdf,.doc,.docx',
                'class': 'form-control',
            })
        }


class CompanyTypeForm(forms.Form):
    COMPANY_TYPES = [
        ('Startup', 'Startup'),
        ('MNC', 'MNC'),
        ('Product_based', 'Product-based'),
        ('Service_based', 'Service-based'),
    ]
    company_type = forms.ChoiceField(
        choices=COMPANY_TYPES,
        widget=forms.Select(attrs={'class': 'form-control'}),
        label='Company Type',
        help_text='Select company type for role analysis'
    )

class ManualResumeAnalysisForm(forms.Form):
    """Form for manual resume text + metadata input."""
    resume_text = forms.CharField(
        widget=forms.Textarea(attrs={
            'rows': 10, 'class': 'form-control',
            'placeholder': 'Paste your full resume text here...'
        }),
        label='Resume Content',
        help_text='Paste the full text from your resume (or key sections)'
    )
    graduation_year = forms.IntegerField(
        min_value=2000, max_value=datetime.now().year + 5,
        widget=forms.NumberInput(attrs={'class': 'form-control'}),
        label='Graduation Year'
    )
    current_year = forms.IntegerField(
        min_value=2000, max_value=datetime.now().year + 5,
        initial=datetime.now().year,
        widget=forms.NumberInput(attrs={'class': 'form-control'}),
        label='Current Year (Analysis Year)'
    )
    skills = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label='Skills (comma-separated)',
        help_text='e.g., Python, React, SQL, Git'
    )
    degree = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label='Degree / Field of Study',
        help_text='e.g., B.Tech Computer Science'
    )
    projects = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        required=False,
        label='Projects',
        help_text='List your projects (brief)'
    )
    experience = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        required=False,
        label='Experience',
        help_text='Work/internship experience (brief)'
    )

class PlacementInputForm(forms.Form):
    """
    Form for placement prediction inputs: manual skills + resume (text or file).
    """
    manual_skills = forms.CharField(
        widget=forms.Textarea(attrs={
            'rows': 4, 
            'class': 'form-control',
            'placeholder': 'Python, Django, SQL, React, Git, Docker, AWS...'
        }),
        label="Your Current Skills",
        help_text="Comma-separated list of your skills and technologies"
    )
    resume_text = forms.CharField(
        widget=forms.Textarea(attrs={
            'rows': 6, 
            'class': 'form-control',
            'placeholder': 'Paste your resume content here (skills, projects, experience sections)...'
        }),
        required=False,
        label="Resume Content (Optional)",
        help_text="Paste text from your resume for skill extraction, or upload file below"
    )
    resume_file = forms.FileField(
        required=False,
        widget=forms.FileInput(attrs={
            'accept': '.pdf,.txt,.doc,.docx',
            'class': 'form-control'
        }),
        label="Or Upload Resume File (Optional)"
    )

