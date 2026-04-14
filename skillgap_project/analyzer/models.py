"""
MODELS.PY - Database Models for Skill Gap Analyzer
=================================================
This file defines all database tables and their relationships.

Models:
1. StudentProfile - Extended user information
2. Skill - Master data for all skills
3. Company - Recruiting companies
4. JobRole - Job positions available
5. JobRoleSkill - M2M relationship for required skills per role
6. StudentSkill - M2M relationship for student's current skills
7. LearningResource - Resources to learn specific skills
"""

from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


class StudentProfile(models.Model):
    """
    Extended student information linked to Django User model.
    
    Relationship: One Student has One Profile (1:1)
    This extends Django's User model with academic information.
    
    Example:
        Student Rahul → User(username='rahul') + StudentProfile(year='TY')
    """
    
    YEAR_CHOICES = [
        ('FY', 'First Year'),
        ('SY', 'Second Year'),
        ('TY', 'Third Year'),
        ('FIN', 'Final Year'),
    ]
    
    DEPARTMENT_CHOICES = [
        ('CSE', 'Computer Science & Engineering'),
        ('IT', 'Information Technology'),
        ('ECE', 'Electronics & Communication'),
        ('ME', 'Mechanical Engineering'),
        ('CE', 'Civil Engineering'),
    ]
    
    # Link to Django's built-in User model (One-to-One)
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    
    # Academic information
    phone_number = models.CharField(max_length=15, help_text="Student's contact number")
    college_name = models.CharField(max_length=200, help_text="College/University name")
    department = models.CharField(max_length=10, choices=DEPARTMENT_CHOICES)
    year = models.CharField(max_length=5, choices=YEAR_CHOICES)
    cgpa = models.FloatField(
        validators=[MinValueValidator(0.0), MaxValueValidator(10.0)],
        help_text="Cumulative GPA (0-10 scale)"
    )
    
    # Career Gap Analysis Fields (NEW)
    graduation_year = models.IntegerField(
        default=2024,
        validators=[MinValueValidator(2010), MaxValueValidator(2100)],
        help_text="Year of graduation (e.g., 2024)"
    )
    
    industry_preference = models.CharField(
        max_length=100,
        blank=True,
        help_text="Preferred industry (e.g., fintech, healthcare, e-commerce)"
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True, help_text="Account creation date")
    updated_at = models.DateTimeField(auto_now=True, help_text="Last updated date")
    
    class Meta:
        verbose_name_plural = "Student Profiles"
        ordering = ['-created_at']  # Newest first
    
    def __str__(self):
        """String representation of student profile"""
        return f"{self.user.username} - {self.year} {self.department}"


class Skill(models.Model):
    """
    Master data for all technical and soft skills.
    
    This is a global, reusable table. Each skill defined once.
    Used as reference by JobRoleSkill and StudentSkill.
    
    Examples:
        - Python (Backend)
        - Django (Backend)
        - MySQL (Database)
        - Git (DevOps)
        - Communication (Soft Skills)
    """
    
    CATEGORY_CHOICES = [
        ('Backend', 'Backend Development'),
        ('Frontend', 'Frontend Development'),
        ('Database', 'Database Management'),
        ('DevOps', 'DevOps & Infrastructure'),
        ('Mobile', 'Mobile Development'),
        ('Data', 'Data Science & Analytics'),
        ('SoftSkills', 'Soft Skills'),
        ('Other', 'Other'),
    ]
    
    DIFFICULTY_CHOICES = [
        ('Beginner', 'Beginner Level'),
        ('Intermediate', 'Intermediate Level'),
        ('Advanced', 'Advanced Level'),
    ]
    
    name = models.CharField(
        max_length=100, 
        unique=True,
        help_text="Skill name (e.g., 'Python', 'Django', 'MySQL')"
    )
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    description = models.TextField(
        help_text="What is this skill used for?"
    )
    difficulty_level = models.CharField(
        max_length=15, 
        choices=DIFFICULTY_CHOICES,
        default='Intermediate'
    )
    
    class Meta:
        verbose_name_plural = "Skills"
        ordering = ['category', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.category})"


class Company(models.Model):
    """
    Recruiting companies that participate in placements.
    
    Examples:
        - TCS (Tata Consultancy Services)
        - Infosys
        - Wipro
        - Accenture
    """
    

    name = models.CharField(
        max_length=200, 
        unique=True,
        help_text="Full company name"
    )
    code = models.CharField(
        max_length=20, 
        unique=True,
        help_text="Short code (e.g., 'TCS', 'INFY')"
    )
    company_type = models.CharField(
        max_length=20,
        choices=[
            ('Startup', 'Startup'),
            ('MNC', 'MNC'),
            ('Product_based', 'Product-based'),
            ('Service_based', 'Service-based'),
        ],
        default='Service_based',
        help_text="Company type: Startup/MNC/Product/Service"
    )
    description = models.TextField(help_text="Brief company overview")
    website = models.URLField(blank=True, help_text="Company website")
    headquarters = models.CharField(max_length=200, help_text="HQ location")
    established_year = models.IntegerField(help_text="Year company was founded")
    # Default minimum eligibility score for roles under this company (0-100)
    minimum_eligibility_score = models.IntegerField(
        default=70,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Default minimum placement readiness (%) for roles under this company"
    )

    
    class Meta:
        verbose_name_plural = "Companies"
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.code})"


class JobRole(models.Model):
    """
    Specific job roles offered by companies.
    
    Relationship: One Company has Many JobRoles (1:M)
    
    Examples:
        - TCS → Junior Python Developer
        - TCS → Junior Frontend Developer
        - Infosys → Data Analyst
    """
    
    EXPERIENCE_CHOICES = [
        (0, 'Fresher (0 years)'),
        (1, '1 year'),
        (2, '2 years'),
        (3, '3+ years'),
    ]
    
    company = models.ForeignKey(
        Company, 
        on_delete=models.CASCADE,
        related_name='job_roles',
        help_text="Company offering this role"
    )
    
    title = models.CharField(
        max_length=200,
        help_text="Job position title"
    )
    description = models.TextField(help_text="Role responsibilities and requirements")
    required_experience = models.IntegerField(
        choices=EXPERIENCE_CHOICES,
        help_text="Minimum experience required"
    )
    salary_range = models.CharField(
        max_length=50,
        help_text="Expected salary (e.g., '3.5-4.5 LPA')"
    )
    # Minimum eligibility score for this role (0-100)
    minimum_eligibility_score = models.IntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Minimum placement readiness (%) required to be eligible. If empty, company's default is used."
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = "Job Roles"
        ordering = ['company', 'title']
    
    def __str__(self):
        return f"{self.company.code} - {self.title}"


class JobRoleSkill(models.Model):
    """
    Many-to-Many relationship: JobRole ←→ Skill
    
    Tracks which skills are required for each job role.
    Includes proficiency level and mandatory status.
    
    Example:
        - TCS Junior Dev role requires:
          * Python (Intermediate, Mandatory)
          * Django (Intermediate, Mandatory)
          * Git (Basic, Mandatory)
          * AWS (Intermediate, Optional)
    """
    
    PROFICIENCY_CHOICES = [
        ('Basic', 'Basic Knowledge'),
        ('Intermediate', 'Intermediate Level'),
        ('Expert', 'Expert Level'),
    ]
    
    job_role = models.ForeignKey(
        JobRole,
        on_delete=models.CASCADE,
        related_name='required_skills',
        help_text="Job role this skill is required for"
    )
    
    skill = models.ForeignKey(
        Skill,
        on_delete=models.CASCADE,
        related_name='job_roles',
        help_text="Required skill"
    )
    
    proficiency_level = models.CharField(
        max_length=15,
        choices=PROFICIENCY_CHOICES,
        default='Intermediate',
        help_text="Required proficiency level for this role"
    )
    
    is_mandatory = models.BooleanField(
        default=True,
        help_text="True if must-have, False if nice-to-have"
    )
    
    class Meta:
        verbose_name_plural = "Job Role Skills"
        unique_together = ('job_role', 'skill')  # Can't add same skill twice to one role
        ordering = ['-is_mandatory', 'skill']
    
    def __str__(self):
        return f"{self.job_role.title} → {self.skill.name}"


class StudentSkill(models.Model):
    """
    Many-to-Many relationship: StudentProfile ←→ Skill
    
    Tracks student's CURRENT skills and proficiency levels.
    This is data entered by student during self-assessment.
    
    Supports both pre-defined skills and custom skills.
    
    Example:
        Student Rahul has:
        * Python (Intermediate, Verified) - pre-defined skill
        * Django (Basic, Not Verified) - pre-defined skill
        * My Custom Skill (Intermediate) - custom skill
        * MySQL (Intermediate, Verified) - pre-defined skill
    """
    
    PROFICIENCY_CHOICES = [
        ('Basic', 'Basic Knowledge'),
        ('Intermediate', 'Intermediate Level'),
        ('Expert', 'Expert Level'),
    ]
    
    student = models.ForeignKey(
        StudentProfile,
        on_delete=models.CASCADE,
        related_name='skills',
        help_text="Student who has this skill"
    )
    
    skill = models.ForeignKey(
        Skill,
        on_delete=models.CASCADE,
        related_name='students',
        help_text="Skill student has",
        null=True,
        blank=True
    )
    
    custom_skill_name = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        help_text="Custom skill name if not from pre-defined list"
    )
    
    proficiency_level = models.CharField(
        max_length=15,
        choices=PROFICIENCY_CHOICES,
        default='Intermediate',
        help_text="Student's current proficiency"
    )
    
    verified = models.BooleanField(
        default=False,
        help_text="Admin verified this skill"
    )
    
    dsa_language = models.CharField(
        max_length=50,
        null=True,
        blank=True,
        help_text="DSA language selection (e.g., Python, Java, C++)"
    )
    
    added_on = models.DateTimeField(
        auto_now_add=True,
        help_text="When student added this skill"
    )
    
    class Meta:
        verbose_name_plural = "Student Skills"
        ordering = ['-verified', '-added_on']
    
    def get_skill_name(self):
        """Return skill name - either from Skill model or custom_skill_name"""
        if self.skill:
            return self.skill.name
        return self.custom_skill_name or "Unknown Skill"
    
    def __str__(self):
        status = "✓" if self.verified else "○"
        skill_name = self.get_skill_name()
        return f"{status} {self.student.user.username} - {skill_name}"


class LearningResource(models.Model):
    """
    Learning materials for each skill.
    
    Relationship: One Skill has Many Resources (1:M)
    
    Examples:
        - Python:
          * "Python Official Documentation" (Free)
          * "Complete Python Course on Udemy" (Paid)
          * "Python Tutorial - GeeksforGeeks" (Free)
    """
    
    RESOURCE_TYPE_CHOICES = [
        ('Video', 'Video Course'),
        ('Article', 'Article/Blog'),
        ('Course', 'Online Course'),
        ('Documentation', 'Official Documentation'),
        ('Book', 'Book/eBook'),
        ('Tutorial', 'Interactive Tutorial'),
        ('Other', 'Other'),
    ]
    
    skill = models.ForeignKey(
        Skill,
        on_delete=models.CASCADE,
        related_name='resources',
        help_text="Skill this resource teaches"
    )
    
    title = models.CharField(
        max_length=300,
        help_text="Resource title"
    )
    
    resource_type = models.CharField(
        max_length=20,
        choices=RESOURCE_TYPE_CHOICES,
        help_text="Type of learning material"
    )
    
    url = models.URLField(
        help_text="Link to the resource"
    )
    
    description = models.TextField(
        blank=True,
        help_text="Brief description of what this resource covers"
    )
    
    difficulty_level = models.CharField(
        max_length=15,
        choices=[
            ('Beginner', 'Beginner'),
            ('Intermediate', 'Intermediate'),
            ('Advanced', 'Advanced'),
        ],
        default='Intermediate',
        help_text="Recommended difficulty level"
    )
    
    estimated_hours = models.IntegerField(
        help_text="Estimated time to complete (in hours)"
    )
    
    is_free = models.BooleanField(
        default=True,
        help_text="True if free, False if paid"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural = "Learning Resources"
        ordering = ['-is_free', 'difficulty_level']
    
    def __str__(self):
        cost = "FREE" if self.is_free else "PAID"
        return f"{self.skill.name} - {self.title} [{cost}]"


# ============================================================================
# OPTIONAL: Model for tracking student's analysis history
# ============================================================================

class SkillGapAnalysis(models.Model):
    """
    Optional: Track each time a student analyzes a job role.
    Useful for:
    - Tracking student progress over time
    - Analytics (which roles are popular)
    - Recommendations (suggest easier roles first)
    """
    
    student = models.ForeignKey(
        StudentProfile,
        on_delete=models.CASCADE,
        related_name='analyses'
    )
    
    job_role = models.ForeignKey(
        JobRole,
        on_delete=models.CASCADE
    )
    
    # Results snapshot (calculated at analysis time)
    skills_matched = models.IntegerField()
    total_required_skills = models.IntegerField()
    placement_readiness_percentage = models.FloatField()
    
    # Metadata
    analyzed_on = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural = "Skill Gap Analyses"
        ordering = ['-analyzed_on']
    
    def __str__(self):
        return f"{self.student.user.username} → {self.job_role.title} ({self.placement_readiness_percentage}%)"


# ============================================================================
# NEW MODELS FOR ENHANCED FEATURES
# ============================================================================

class IndustryTrend(models.Model):
    """
    Track how skill importance changes year-by-year.
    
    Helps identify:
    - Emerging skills (new + high demand)
    - Declining skills (becoming obsolete)
    - Stable skills (always in demand)
    
    Example:
    - Python (2022): 95% demand → (2024): 98% demand [STABLE]
    - Angular (2022): 70% demand → (2024): 40% demand [DECLINING]
    - Go (2022): 20% demand → (2024): 60% demand [EMERGING]
    """
    
    TREND_TYPE_CHOICES = [
        ('STABLE', 'Stable - Always in demand'),
        ('EMERGING', 'Emerging - Growing demand'),
        ('DECLINING', 'Declining - Becoming obsolete'),
    ]
    
    skill = models.ForeignKey(
        Skill,
        on_delete=models.CASCADE,
        related_name='industry_trends',
        help_text="Skill being tracked"
    )
    
    year = models.IntegerField(
        help_text="Year of this trend data",
        validators=[MinValueValidator(2010), MaxValueValidator(2100)]
    )
    
    # Demand metrics (0-100%)
    demand_percentage = models.FloatField(
        default=50,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Industry demand % (0-100)"
    )
    
    average_salary = models.CharField(
        max_length=50,
        blank=True,
        help_text="Average salary for this skill (e.g., '5-8 LPA')"
    )
    
    trend_type = models.CharField(
        max_length=20,
        choices=TREND_TYPE_CHOICES,
        default='STABLE',
        help_text="Is this skill stable, emerging, or declining?"
    )
    
    notes = models.TextField(
        blank=True,
        help_text="Why this trend? e.g., 'Docker adoption increased'"
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('skill', 'year')
        verbose_name_plural = "Industry Trends"
        ordering = ['-year', 'skill']
        indexes = [
            models.Index(fields=['-year', 'skill']),
            models.Index(fields=['trend_type', 'demand_percentage']),
        ]
    
    def __str__(self):
        return f"{self.skill.name} ({self.year}) - {self.demand_percentage}% demand [{self.trend_type}]"


class ResumeUpload(models.Model):
    """
    Store uploaded resumes and extracted skills.
    Supports AI extraction in future phases.
    
    Example:
    - Student uploads resume.pdf
    - System extracts text
    - AI/NLP extracts skills: {Python: 0.95, Django: 0.87, ...}
    """
    
    student = models.ForeignKey(
        StudentProfile,
        on_delete=models.CASCADE,
        related_name='resumes',
        help_text="Student who uploaded this resume"
    )
    
    resume_file = models.FileField(
        upload_to='resumes/',
        help_text="PDF or DOC file"
    )
    
    # Extracted text from resume
    extracted_text = models.TextField(
        blank=True,
        help_text="Raw text extracted from resume by PyPDF2"
    )
    
    # AI-extracted skills (stored as JSON)
    extracted_skills_json = models.JSONField(
        default=dict,
        blank=True,
        help_text="Skills extracted by NLP (format: {skill_name: float_confidence})"
    )
    
    # Structured review analysis (8-section career coach evaluation)
    structured_review_json = models.JSONField(
        default=dict,
        blank=True,
        help_text="Full structured resume review: {overall_rating, summary, strengths[list], weaknesses[list], etc.}"
    )
    
    # Processing status
    processed = models.BooleanField(
        default=False,
        help_text="Has this resume been processed by NLP?"
    )
    
    processing_error = models.TextField(
        blank=True,
        help_text="Error message if processing failed"
    )
    
    # Metadata
    upload_date = models.DateTimeField(auto_now_add=True)
    processed_date = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name_plural = "Resume Uploads"
        ordering = ['-upload_date']
    
    def __str__(self):
        status = "✓" if self.processed else "○"
        return f"{status} {self.student.user.username} - {self.upload_date.strftime('%Y-%m-%d')}"


class CareerGapRecord(models.Model):
    """
    Track career progression and gaps.
    
    Helps answer:
    - How many years since graduation?
    - Has student been upskilling?
    - What's the timeline to placement readiness?
    - What's the current career stage?
    """
    
    CAREER_STAGE_CHOICES = [
        ('FRESH_GRAD', 'Fresh Graduate (0-6 months)'),
        ('EARLY_CAREER', 'Early Career (6 months - 1 year)'),
        ('GAP_RISK', 'At Risk of Gap (1-2 years)'),
        ('SIGNIFICANT_GAP', 'Significant Gap (2+ years)'),
    ]
    
    student = models.OneToOneField(
        StudentProfile,
        on_delete=models.CASCADE,
        related_name='career_gap'
    )
    
    # Gap calculation
    graduation_year = models.IntegerField(
        help_text="Student's graduation year (denormalized from StudentProfile)"
    )
    
    current_year = models.IntegerField(
        help_text="Current year (for historical tracking)"
    )
    
    years_since_graduation = models.FloatField(
        editable=False,
        help_text="Automatically calculated"
    )
    
    # Skill degradation factor
    last_upskilling_year = models.IntegerField(
        blank=True,
        null=True,
        help_text="Last year student actively learned new skills"
    )
    
    skill_degradation_percentage = models.FloatField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Estimated % of skills degraded (0-100%)"
    )
    
    # Career stage
    career_stage = models.CharField(
        max_length=30,
        choices=CAREER_STAGE_CHOICES,
        help_text="Current career stage"
    )
    
    # Metadata
    last_updated = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural = "Career Gap Records"
    
    def __str__(self):
        return f"{self.student.user.username} - {self.years_since_graduation:.1f} years, Stage: {self.career_stage}"
    
    def save(self, *args, **kwargs):
        """Auto-calculate gaps and career stage on save."""
        from datetime import datetime
        
        self.current_year = datetime.now().year
        self.graduation_year = self.student.graduation_year
        self.years_since_graduation = self.current_year - self.graduation_year
        
        # Determine career stage based on years since graduation
        if self.years_since_graduation < 0.5:
            self.career_stage = 'FRESH_GRAD'
        elif self.years_since_graduation < 1:
            self.career_stage = 'EARLY_CAREER'
        elif self.years_since_graduation < 2:
            self.career_stage = 'GAP_RISK'
        else:
            self.career_stage = 'SIGNIFICANT_GAP'
        
        # Estimate skill degradation if no upskilling
        if self.last_upskilling_year:
            years_without_upskilling = self.current_year - self.last_upskilling_year
        else:
            years_without_upskilling = self.years_since_graduation
        
        # Skills degrade ~2.5% per year of inactivity
        self.skill_degradation_percentage = min(
            years_without_upskilling * 2.5,
            100
        )
        
        super().save(*args, **kwargs)


# ============================================================================
# STUDY PLAN MODELS - 30-DAY LEARNING ROADMAP
# ============================================================================

class StudyPlan(models.Model):
    """
    Auto-generated 30-day learning plans for missing skills.
    
    Created when student has skill gaps.
    
    Example:
    - StudentProfile: Rahul
    - MissingSkill: Django
    - Plan: 30 days to learn Django from Beginner → Intermediate
    - Tasks: 30 daily tasks (Day 1: Install Django, Day 2: Create project, etc.)
    """
    
    PLAN_STATUS_CHOICES = [
        ('PLANNING', 'Planning Phase'),
        ('ACTIVE', 'Currently Active'),
        ('PAUSED', 'Paused'),
        ('COMPLETED', 'Completed'),
        ('ABANDONED', 'Abandoned'),
    ]
    
    student = models.ForeignKey(
        StudentProfile,
        on_delete=models.CASCADE,
        related_name='study_plans',
        help_text="Student this plan is for"
    )
    
    skill = models.ForeignKey(
        Skill,
        on_delete=models.CASCADE,
        related_name='study_plans',
        help_text="Skill to be learned"
    )
    
    job_role = models.ForeignKey(
        JobRole,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="Target job role requiring this skill"
    )
    
    # Plan details
    target_proficiency = models.CharField(
        max_length=15,
        choices=[
            ('Basic', 'Basic Knowledge'),
            ('Intermediate', 'Intermediate Level'),
            ('Expert', 'Expert Level'),
        ],
        default='Intermediate',
        help_text="Target proficiency level"
    )
    
    status = models.CharField(
        max_length=20,
        choices=PLAN_STATUS_CHOICES,
        default='PLANNING',
        help_text="Current plan status"
    )
    
    # Plan duration: Always 30 days, but can be customized
    duration_days = models.IntegerField(
        default=30,
        help_text="Total days in this plan"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name_plural = "Study Plans"
        ordering = ['-created_at']
        unique_together = ('student', 'skill', 'target_proficiency')
    
    def __str__(self):
        return f"{self.student.user.username} → {self.skill.name} ({self.status})"
    
    @property
    def progress_percentage(self):
        """Calculate % of tasks completed"""
        tasks = self.tasks.all()
        if not tasks.exists():
            return 0
        completed = tasks.filter(completed=True).count()
        return (completed / tasks.count()) * 100
    
    @property
    def days_remaining(self):
        """Calculate days left in plan"""
        if self.status == 'COMPLETED':
            return 0
        from datetime import timedelta
        if self.started_at:
            end_date = self.started_at + timedelta(days=self.duration_days)
            remaining = (end_date - timezone.now()).days
            return max(0, remaining)
        return self.duration_days


class StudyPlanTask(models.Model):
    """
    Individual daily tasks within a study plan.
    
    Example tasks for Django (30-day plan):
    - Day 1: Install Django & Create Virtual Environment
    - Day 2: Create Django Project & App
    - Day 3: Understanding Models
    - Day 4: ORM & Database Queries
    ...
    - Day 30: Deployment & Best Practices
    """
    
    plan = models.ForeignKey(
        StudyPlan,
        on_delete=models.CASCADE,
        related_name='tasks',
        help_text="Plan this task belongs to"
    )
    
    day_number = models.IntegerField(
        help_text="Day number (1-30)",
        validators=[MinValueValidator(1), MaxValueValidator(365)]
    )
    
    title = models.CharField(
        max_length=300,
        help_text="Task title/objective"
    )
    
    description = models.TextField(
        help_text="Detailed task description (markdown supported)"
    )
    
    learning_resource = models.ForeignKey(
        LearningResource,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="Recommended learning material"
    )
    
    estimated_hours = models.FloatField(
        default=2.0,
        help_text="Estimated hours to complete"
    )
    
    completed = models.BooleanField(
        default=False,
        help_text="Has student completed this task?"
    )
    
    completed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When student marked as complete"
    )
    
    notes = models.TextField(
        blank=True,
        help_text="Student's notes on this task"
    )
    
    class Meta:
        verbose_name_plural = "Study Plan Tasks"
        ordering = ['plan', 'day_number']
        unique_together = ('plan', 'day_number')
    
    def __str__(self):
        status = "✓" if self.completed else "○"
        return f"{status} Day {self.day_number}: {self.title}"




class LogEntry(models.Model):
    """
    Track user activity logs (login, logout, analysis runs).
    
    Example:
        - User 'rahul' logged out at 2024-03-28 10:30 IP:127.0.0.1
    """
    
    ACTION_CHOICES = [
        ('login', 'User Login'),
        ('logout', 'User Logout'),
        ('analysis', 'Skill Analysis Run'),
        ('register', 'User Registration'),
    ]
    
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE,
        related_name='activity_logs'
    )
    action = models.CharField(
        max_length=20,
        choices=ACTION_CHOICES
    )
    timestamp = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(null=True, blank=True)
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name_plural = 'Activity Logs'
    
    def __str__(self):
        return f"{self.user.username} - {self.get_action_display()} ({self.timestamp})"


# ============================================================================
# HELPFUL DOCSTRING SUMMARY
# ============================================================================

"""
DATABASE RELATIONSHIPS SUMMARY:

1. User (Django) ←→ StudentProfile (1:1)
   └─ Each student has one profile

2. StudentProfile ←→ Skill (M:M via StudentSkill)
   └─ Student can have many skills, skill can belong to many students

3. JobRole ←→ Skill (M:M via JobRoleSkill)
   └─ Role requires many skills, skill required by many roles

4. Skill ←→ LearningResource (1:M)
   └─ One skill has many resources

5. Company ←→ JobRole (1:M)
   └─ Company offers many roles

6. User ←→ LogEntry (1:M)
   └─ User activity tracking

FLOW:
Student registers → StudentProfile + LogEntry('register') created
Student lists skills → StudentSkill entries created
Student picks role → Fetch JobRoleSkill requirements
Compare → StudentSkill vs JobRoleSkill + LogEntry('analysis')
Gap Analysis → Generate report with LearningResource recommendations
Logout → LogEntry('logout') + redirect to register
"""

