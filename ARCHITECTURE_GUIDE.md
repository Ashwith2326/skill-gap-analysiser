# 🏗️ COMPLETE ARCHITECTURE & FEATURES GUIDE
## Skill Gap Analyzer - System Design & Implementation

---

## 📚 TABLE OF CONTENTS

1. [System Architecture](#system-architecture)
2. [Database Design](#database-design)
3. [Core Algorithms](#core-algorithms)
4. [Feature Breakdown](#feature-breakdown)
5. [User Roles & Permissions](#user-roles--permissions)
6. [API Endpoints](#api-endpoints)
7. [Code Organization](#code-organization)
8. [Security Implementation](#security-implementation)
9. [Performance Optimization](#performance-optimization)

---

## 🏗️ SYSTEM ARCHITECTURE

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     CLIENT LAYER (Frontend)                  │
│  HTML Templates • Bootstrap CSS • JavaScript • Browser        │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTP Requests
                       ↓
┌─────────────────────────────────────────────────────────────┐
│                   DJANGO APPLICATION                         │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │  URL Router (urls.py)                                   │ │
│  │  Directs HTTP requests to appropriate view functions    │ │
│  └────────────────┬────────────────────────────────────────┘ │
│                   ↓                                           │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │  Views (views.py)                                       │ │
│  │  • Authentication (login, register, logout)            │ │
│  │  • Student Dashboard                                    │ │
│  │  • Skill Gap Analysis                                   │ │
│  │  • Admin Panel Management                               │ │
│  │  • Career Gap Analysis                                  │ │
│  │  • Resume Analysis                                      │ │
│  │  • Analytics & Predictions                              │ │
│  └────────────────┬────────────────────────────────────────┘ │
│                   ↓                                           │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │  Business Logic                                         │ │
│  │  • skills_analyzer.py (Skill gap calculation)           │ │
│  │  • career_gap_calculator.py (Career readiness)          │ │
│  │  • resume_analyzer.py (Resume parsing)                  │ │
│  │  • industry_trend_comparator.py (Market analysis)       │ │
│  └────────────────┬────────────────────────────────────────┘ │
│                   ↓                                           │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │  Models (models.py) - Data Layer                        │ │
│  │  • StudentProfile                                       │ │
│  │  • Skill                                                │ │
│  │  • Company                                              │ │
│  │  • JobRole                                              │ │
│  │  • And more (see Database Design section)               │ │
│  └────────────────┬────────────────────────────────────────┘ │
└──────────────────────┬──────────────────────────────────────┘
                       │ SQL Queries
                       ↓
┌─────────────────────────────────────────────────────────────┐
│                  DATABASE LAYER                              │
│  SQLite (Development) / PostgreSQL (Production)              │
│  • Users (Django built-in)                                   │
│  • Students, Skills, Companies, Job Roles, etc.              │
└─────────────────────────────────────────────────────────────┘
```

### MVC (Model-View-Controller) Pattern

```
User Action (e.g., click "View Companies")
         ↓
URL Routing (urls.py)
         ↓
Controller/View (views.py: company_list function)
         ↓
Model (models.py: queries Company model)
         ↓
Database
         ↓ (returns data)
View Template (templates/analyzer/company_list.html)
         ↓ (renders HTML)
Browser (displays page)
```

---

## 🗄️ DATABASE DESIGN

### Entity-Relationship Diagram

```
┌──────────────┐
│ User (Django)│  (Built-in Django model)
└┬───────────┬─┘
 │           │
 │ (1:1)     │ (M:M)
 ↓           ↓
┌──────────────────────┐    ┌─────────────┐
│ StudentProfile       │    │ StudentSkill│
├──────────────────────┤    ├─────────────┤
│ id (PK)              │    │ student (FK)│
│ user_id (FK, U)      │    │ skill (FK)  │
│ phone_number         │    │ proficiency │
│ college_name         │    │ dsa_language│
│ department           │    └──────┬──────┘
│ year                 │           │ (M:1)
│ cgpa                 │           │
│ graduation_year      │      ┌────┴───────┐
│ industry_preference  │      ↓            │
└──────────────────────┘  ┌─────────────┐ │
                          │ Skill       │ │
                          ├─────────────┤ │
                          │ id (PK)     │ │
                          │ name        │ │
                          │ category    │ │
                          │ description │ │
                          │ difficulty  │ │
                          └─────────────┘ │
                                          │ (M:M)
                          ┌─────────────────────┐
                          │ JobRoleSkill        │
                          ├─────────────────────┤
                          │ job_role (FK)       │
                          │ skill (FK)          │
                          │ proficiency_level   │
                          │ is_mandatory        │
                          └──────────┬──────────┘
                                     │ (M:1)
                          ┌──────────┴──────────┐
                          ↓                     │
                    ┌──────────────────┐        │
                    │ JobRole          │        │
                    ├──────────────────┤        │
                    │ id (PK)          │        │
                    │ company_id (FK)  │        │
                    │ title            │        │
                    │ description      │        │
                    │ salary_range     │        │
                    │ min_score        │        │
                    └────────┬─────────┘        │
                             │ (M:1)           │
                             │                 │
                    ┌────────┴─────────┐        │
                    ↓                  │        │
              ┌──────────────┐         │        │
              │ Company      │         │        │
              ├──────────────┤         │        │
              │ id (PK)      │         │        │
              │ name         │         │        │
              │ code         │         │        │
              │ description  │         │        │
              │ website      │         │        │
              │ min_score    │         │        │
              └──────────────┘         │        │
                                       │        │
         ┌─────────────────────────────┴────────┘
         │
         ↓
    ┌──────────────────────┐
    │ SkillGapAnalysis     │
    ├──────────────────────┤
    │ id (PK)              │
    │ student (FK)         │
    │ job_role (FK)        │
    │ matched_skills       │
    │ missing_skills       │
    │ match_percentage     │
    │ created_at           │
    └──────────────────────┘

Legend:
PK = Primary Key (unique identifier)
FK = Foreign Key (reference to another table)
U = Unique (no duplicates allowed)
M:M = Many-to-Many relationship
M:1 = Many-to-One or One-to-Many relationship
(1:1) = One-to-One relationship
```

### Model Definitions

#### 1. **StudentProfile** (Extends Django User)
```python
- user: OneToOneField(User)  # Links to Django's built-in User
- phone_number: str
- college_name: str
- department: Choice(CSE, IT, ECE, ME, CE)
- year: Choice(FY, SY, TY, FIN)
- cgpa: float (0-10)
- graduation_year: int
- industry_preference: str
- created_at: datetime
- updated_at: datetime
```

**Purpose:** Extends Django's User model with academic information.  
**One-to-One Relationship:** Each User has exactly one StudentProfile.

#### 2. **Skill** (Master Data)
```python
- name: str (unique)
- category: Choice(Backend, Frontend, Database, DevOps, Mobile, Data, SoftSkills)
- description: text
- difficulty_level: Choice(Beginner, Intermediate, Advanced)
```

**Purpose:** Central repository of all skills. Referenced by:
- JobRoleSkill (required for jobs)
- StudentSkill (student's current skills)

#### 3. **Company** (Employer)
```python
- name: str (unique)
- code: str (unique, e.g., 'TCS')
- description: text
- website: URL
- headquarters: str
- established_year: int
- minimum_eligibility_score: int (0-100)
```

**Purpose:** Recruiting companies. Has many JobRoles.

#### 4. **JobRole** (Job Position)
```python
- company: ForeignKey(Company)  # Which company offers this role
- title: str
- description: text
- required_experience: Choice(0, 1, 2, 3+ years)
- salary_range: str (e.g., '3.5-4.5 LPA')
- minimum_eligibility_score: int (0-100)
- created_at: datetime
- updated_at: datetime
```

**Purpose:** Specific job positions offered by companies.

#### 5. **JobRoleSkill** (M:M Many-to-Many)
```python
- job_role: ForeignKey(JobRole)
- skill: ForeignKey(Skill)
- proficiency_level: Choice(Basic, Intermediate, Expert)
- is_mandatory: bool
```

**Purpose:** Links JobRoles to required Skills with proficiency level.  
**Example:** "Python Developer" role requires [Python (Intermediate, Mandatory), Django (Intermediate, Mandatory), Git (Basic, Mandatory)]

#### 6. **StudentSkill** (M:M Many-to-Many)
```python
- student: ForeignKey(StudentProfile)
- skill: ForeignKey(Skill)
- proficiency_level: Choice(Basic, Intermediate, Expert)
- dsa_language: str (DSA language preferences)
- added_date: datetime
```

**Purpose:** Tracks student's current skills and proficiency levels.

#### 7. **SkillGapAnalysis** (Analysis Results)
```python
- student: ForeignKey(StudentProfile)
- job_role: ForeignKey(JobRole)
- matched_skills: JSONField (skills student has)
- missing_skills: JSONField (skills student needs)
- match_percentage: float (0-100)
- created_at: datetime
```

**Purpose:** Stores results of skill gap analysis for tracking over time.

#### 8. **StudyPlan** (Learning Path)
```python
- student: ForeignKey(StudentProfile)
- skill: ForeignKey(Skill)
- duration_days: int
- created_at: datetime
- updated_at: datetime
```

**Purpose:** Student's personalized learning plan for acquiring missing skills.

---

## 🧠 CORE ALGORITHMS

### Algorithm 1: Skill Gap Analysis

**Location:** `analyzer/skills_analyzer.py`

**Purpose:** Compare student's skills with job role requirements and identify gaps.

**Algorithm:**
```
INPUT:
  - student_skills: List of skills student has + proficiency levels
  - job_role_skills: List of required skills for the role + proficiency levels

PROCESS:
  1. Convert both lists to sets of skill IDs
  
  2. Calculate:
     - matched_skills = student_skills ∩ job_role_skills
     - missing_skills = job_role_skills - student_skills
  
  3. Calculate proficiency gaps:
     FOR EACH matched_skill:
       student_level = get_proficiency(student_skills, skill)
       required_level = get_proficiency(job_role_skills, skill)
       IF student_level < required_level:
         ADD to proficiency_gaps
  
  4. Calculate match percentage:
     match % = (matched_skills / job_role_skills) * 100
  
  5. Weight mandatory vs optional:
     IF skill is_mandatory:
       missing importance = HIGH
     ELSE:
       missing importance = LOW

OUTPUT:
  {
    'matched_skills': [...],
    'missing_skills': [...],
    'proficiency_gaps': [...],
    'match_percentage': float,
    'recommendation': 'Suitable', 'Moderate', or 'Not Suitable'
  }
```

**Example:**
```
Student Skills:         Required Skills:
✓ Python (Intermediate) ✓ Python (Intermediate) ✓
✓ Git (Basic)           ✓ Django (Intermediate) ✗ MISSING
✗                       ✓ PostgreSQL (Basic)    ✗ MISSING
                        ✓ Git (Basic)           ✓

RESULT:
- Matched: 2/4 skills (50%)
- Missing: Django, PostgreSQL
- Verdict: Student needs 2 weeks to upskill
```

### Algorithm 2: Career Gap Analysis

**Location:** `analyzer/career_gap_calculator.py`

**Purpose:** Predict career readiness and placement likelihood based on current skills vs market requirements.

**Algorithm:**
```
INPUT:
  - student_profile: StudentProfile object
  - current_year: int
  - skills_by_graduation_year: Historical data about required skills

PROCESS:
  1. Calculate skill degradation (time-based):
     years_until_graduation = graduation_year - current_year
     degradation_rate = years_until_graduation * 2.5%/year
     
     EXAMPLE: 2 years until graduation
     degradation = 2 * 2.5% = 5% skill loss expected
  
  2. Analyze industry trends:
     emerging_skills = current_market_trends - student_skills
     declining_skills = legacy_skills - emerging_skills
     
     Skills gaining adoption:
       - AI/ML, Cloud, DevOps, Data Science
     Skills declining:
       - Desktop apps, Monolithic architecture
  
  3. Calculate placement readiness score:
     score = (
       student_skill_strength * 0.40 +    # 40% current skills
       skill_currency * 0.30 +            # 30% skill relevance
       industry_alignment * 0.20 +        # 20% market fit
       academic_performance * 0.10        # 10% CGPA
     )
  
  4. Determine risk level:
     IF score > 80:
       risk = 'LOW (High placement probability)'
     ELIF score > 60:
       risk = 'MODERATE (Need upskilling)'
     ELSE:
       risk = 'HIGH (Urgent action needed)'
  
  5. Generate recommendations:
     IF risk == HIGH:
       recommend_urgent_skills = trending_skills
     IF skill_degradation > 10%:
       recommend_refresher_courses = deprecated_skills
     IF emerging_skills > 3:
       recommend_new_learning = emerging_technologies

OUTPUT:
  {
    'risk_level': 'LOW|MODERATE|HIGH',
    'readiness_score': float (0-100),
    'career_stage': 'Strong|Ready|Needs Support|Critical',
    'recommendations': [...],
    'skill_evolution': {...},
    'estimated_degradation': float,
    'placement_probability': float (0-100)
  }
```

### Algorithm 3: Resume Analysis

**Location:** `analyzer/resume_analyzer.py`

**Purpose:** Extract skills from resume using NLP and compare with job requirements.

**Algorithm:**
```
INPUT:
  - resume_file: PDF/TXT file

PROCESS:
  1. Extract text from resume:
     text = extract_text_from_pdf(resume_file)
  
  2. Tokenize and clean:
     tokens = preprocess_text(text)
  
  3. Skill matching (keyword + NLP):
     extracted_skills = []
     FOR EACH skill in master_skills:
       IF skill.name in text OR similar(skill.name, text):
         extracted_skills.append(skill)
  
  4. Extract experience:
     years_experience = extract_years(text)
     companies_worked = extract_companies(text)
  
  5. Calculate resume quality score:
     score = (
       skill_count/average_skills_for_role * 0.40 +
       years_experience/required_experience * 0.30 +
       education_relevance * 0.20 +
       project_count/expected_projects * 0.10
     )
  
  6. Match against job role:
     matched = intersection(extracted_skills, job_role_skills)
     missing = job_role_skills - matched

OUTPUT:
  {
    'extracted_skills': [...],
    'years_experience': int,
    'companies': [...],
    'resume_quality_score': float (0-100),
    'matched_roles': [role1, role2, ...],
    'match_percentages': {...}
  }
```

### Algorithm 4: Industry Trend Comparison

**Location:** `analyzer/industry_trend_comparator.py`

**Purpose:** Compare student's skills with current industry trends and emerging technologies.

**Key Metrics:**
```
1. Skill Demand Index (trending skills):
   SDI = (jobs_posted_for_skill / total_jobs) * 100
   
2. Skill Supply Index (saturation):
   SSI = (candidates_with_skill / total_candidates) * 100
   
3. Opportunity Score:
   OS = SDI / (SSI + 1)  (higher is better)
   
4. Growth Rate (annual):
   GR = (current_demand - previous_demand) / previous_demand * 100

EXAMPLE:
- Python: SDI=45%, SSI=55%, OS=0.82 (Saturated but essential)
- Kubernetes: SDI=12%, SSI=8%, OS=1.50 (High opportunity)
- Blockchain: SDI=8%, SSI=25%, OS=0.32 (Low opportunity)
```

---

## 📋 FEATURE BREAKDOWN

### 1. AUTHENTICATION & AUTHORIZATION

#### Login Feature
```
Flow:
1. User visits /login/
2. Enters username & password
3. Django authenticates against User table
4. If valid: creates session, redirects to dashboard
5. If invalid: shows error message

Security:
- Passwords hashed using PBKDF2 (Django default)
- Session cookies auto-expire
- CSRF tokens prevent form hijacking
```

**Code Location:** `views.py: user_login()`

#### Registration Feature
```
Flow:
1. User visits /register/
2. Fills form (username, email, password, academic info)
3. Validates:
   - Password match
   - Username unique
   - Email unique
4. Creates User + StudentProfile
5. Redirects to login

Fields Collected:
- Username, Email, Password
- Phone number
- College name
- Department (CSE, IT, ECE, ME, CE)
- Year (FY, SY, TY, FIN)
- CGPA
```

**Code Location:** `views.py: register()`

### 2. STUDENT DASHBOARD

#### Skill Selection
```
Purpose: Student selects skills they know

Interface:
1. All skills grouped by category:
   - Backend Development
   - Frontend Development
   - Database Management
   - DevOps & Infrastructure
   - Mobile Development
   - Data Science & Analytics
   - Soft Skills

2. For each skill, select proficiency:
   - Basic (beginner knowledge)
   - Intermediate (can work with)
   - Expert (can teach others)

3. For DSA-related skills, select preferred language:
   - Python, Java, C++, JavaScript

Storage:
- Creates StudentSkill records in database
- Link between Student and Skill
- Tracks proficiency level and DSA language choice
```

**Code Location:** `views.py: dashboard()`  
**Template:** `analyzer/templates/analyzer/dashboard.html`

### 3. SKILL GAP ANALYSIS

#### Core Feature
```
Process:
1. Student selects a job role from company
2. System fetches:
   - Student's current skills
   - Job role's required skills
3. Calculates:
   - Matched skills (student has)
   - Missing skills (needs to learn)
   - Match percentage
4. Displays:
   - Skills you have (green)
   - Skills you need (red)
   - Proficiency gaps (yellow)
   - Learning path recommendation

Calculation:
Match % = (Matched Skills / Total Required Skills) * 100

Verdict:
- >80%: Highly Suitable
- >60%: Moderate Fit
- <60%: Needs Upskilling
```

**Code Location:** `views.py: analyze_gap()`, `skills_analyzer.py`  
**Template:** `analyzer/templates/analyzer/result.html`

### 4. STUDY PLAN GENERATION

#### Learning Path
```
Purpose: Generate personalized learning roadmap

Process:
1. Identify missing skills
2. Sort by:
   - Priority (mandatory > optional)
   - Difficulty (beginner > advanced)
   - Learning time
3. Create timeline:
   - Week 1: Basics
   - Week 2-3: Advanced concepts
   - Week 4: Projects
4. Suggest resources (links, videos, courses)

Output:
- Study Plan with tasks
- Each task has:
  - Skill to learn
  - Duration (days)
  - Resources
  - Checkpoints
```

**Code Location:** `views.py: generate_study_plan()`, `roadmap_generator.py`  
**Model:** StudyPlan, StudyPlanTask

### 5. RESUME UPLOAD & ANALYSIS

#### Resume Parser
```
Purpose: Extract skills from resume

Process:
1. Upload PDF/TXT resume
2. Text extraction using PyPDF2
3. Skill detection:
   - Keyword matching (fast)
   - NLP-based (accurate but slow)
4. Experience extraction:
   - Years of experience
   - Companies worked
   - Projects
5. Scoring:
   - How many skills match job role
   - Experience level fit
6. Recommendations:
   - Roles you're fit for
   - Skills to add to resume
   - Experience gaps

Output:
- Extracted skills (with confidence)
- Matched roles
- Missing skills
```

**Code Location:** `views.py: resume_upload()`, `resume_analyzer.py`  
**Models:** ResumeUpload

### 6. CAREER GAP ANALYSIS

#### Career Readiness Prediction
```
Purpose: Predict placement probability and skill degradation

Factors Analyzed:
1. Current skill strength
2. Time until graduation (skill decay)
3. Industry trends alignment
4. Academic performance (CGPA)
5. Motivation indicators

Predictions:
- Overall placement probability
- Risk level (Low/Moderate/High)
- Timeline (ready now, ready after 3 months, etc.)
- Action items (upskilling, projects, internships)

Visual Output:
- Skill gap visualization
- Career readiness meter
- Timeline projection
```

**Code Location:** `views.py: career_gap_dashboard()`, `career_gap_calculator.py`

### 7. ADMIN DASHBOARD

#### Management Interface
```
Admin Screens:
1. Dashboard Overview
   - Total students
   - Total companies
   - Total job roles
   - Total skills
   - Quick actions

2. Manage Companies
   - Add, edit, delete companies
   - Fields: Name, Code, Description, Website, HQ, Year, Min Score

3. Manage Skills
   - Add, edit, delete skills
   - Fields: Name, Category, Difficulty, Description

4. Manage Job Roles
   - Add, edit, delete roles
   - Select company
   - Add required skills with proficiency
   - Set experience requirements
   - Set salary range

5. Manage Study Plans
   - View created plans
   - Approve/Edit student plans
   - Add resources

6. Resume Management
   - View uploaded resumes
   - Review analysis results
   - Mark as processed

Access Control:
- Only superuser (staff=True) can access
- @login_required decorator
- @staff_member_required decorator
```

**Code Location:** `views.py: admin_dashboard()`, `manage_*()` functions

### 8. ANALYTICS DASHBOARD

#### Data Visualization
```
Metrics Displayed:
1. Student Statistics
   - Total registrations
   - Active students
   - Department distribution
   - Year distribution

2. Skill Statistics
   - Most popular skills
   - Most difficult skills
   - Skill category distribution
   - Trending skills

3. Placement Statistics
   - Average match score
   - Most targeted companies
   - Most common missing skills
   - Success rate by department

4. Career Gap Insights
   - Average skill degradation
   - Risk distribution by year
   - Emerging skill adoption

Charts:
- Pie charts (distributions)
- Line charts (trends)
- Bar charts (comparisons)
- Heatmaps (skills vs companies)
```

**Code Location:** `views.py: analytics_dashboard()`  
**Template:** `analyzer/templates/analyzer/analytics_dashboard.html`

### 9. COMPANY & ROLE BROWSING

#### Company Exploration
```
Features:
1. Company List
   - All companies with
   - Job roles available
   - Eligibility requirements
   - Quick match check

2. Company Detail
   - Company overview
   - List of open roles
   - For each role:
     - Required skills
     - Experience needed
     - Salary range
     - Match % with student

3. Job Role Analysis
   - Detailed role info
   - Required skills breakdown
   - Learning path for missing skills
     - Time commitment
     - Resource recommendations
   - Similar roles in other companies
```

**Code Location:** `views.py: company_list()`, `company_detail()`  
**Templates:** `analyzer/templates/analyzer/company_*.html`

---

## 👥 USER ROLES & PERMISSIONS

### Role 1: Student (Normal User)

**Capabilities:**
- ✅ Register account
- ✅ Login/Logout
- ✅ Update profile
- ✅ Select skills
- ✅ View companies & roles
- ✅ Analyze skill gaps
- ✅ Generate study plans
- ✅ Upload & analyze resume
- ✅ View analytics
- ✅ Track career progress

**Restrictions:**
- ❌ Cannot access admin panel
- ❌ Cannot manage companies
- ❌ Cannot manage skills
- ❌ Cannot manage job roles
- ❌ Cannot view other student profiles
- ❌ Cannot delete data

**Decorators:**
```python
@login_required(login_url='analyzer:login')
def student_function(request):
    pass
```

### Role 2: Admin (Superuser)

**Capabilities:**
- ✅ All student capabilities
- ✅ Access Django admin panel
- ✅ Add/Edit/Delete companies
- ✅ Add/Edit/Delete skills
- ✅ Add/Edit/Delete job roles
- ✅ Create study plans for students
- ✅ View all student profiles
- ✅ Manage resumes
- ✅ View analytics
- ✅ Seed database with test data

**Decorators:**
```python
@staff_member_required
def admin_function(request):
    pass

# OR with custom check:
@login_required
@user_passes_test(lambda u: u.is_staff)
def admin_function(request):
    pass
```

**Creation:**
```bash
python manage.py createsuperuser
# Provide username, email, password
```

---

## 🔌 API ENDPOINTS

### REST API Endpoints

#### Authentication
```
POST /api/login/
  - Username, Password
  - Returns: Token, User Info

POST /api/logout/
  - No parameters
  - Returns: Success message

POST /api/register/
  - User data + academic info
  - Returns: User ID, Profile ID
```

#### Students
```
GET /api/students/
  - Returns: List of all students (admin only)

GET /api/students/<id>/
  - Returns: Student details

PUT /api/students/<id>/
  - Update student info (admin or self only)

GET /api/students/<id>/skills/
  - Returns: Student's skills
```

#### Skills
```
GET /api/skills/
  - Returns: All skills with pagination

GET /api/skills/?category=Backend
  - Filter by category

GET /api/skills/<id>/
  - Get skill details
```

#### Companies & Roles
```
GET /api/companies/
  - Returns: All companies

GET /api/companies/<id>/
  - Company details + jobs

GET /api/roles/
  - All job roles

GET /api/roles/<id>/skills/
  - Required skills for role
```

#### Analysis
```
POST /api/analyze-gap/
  - student_id: int
  - job_role_id: int
  - Returns: Gap analysis result

GET /api/career-gap/<student_id>/
  - Returns: Career gap report

POST /api/resume-analyze/
  - resume_file: file
  - Returns: Extracted skills, matched roles
```

### URL-based API Endpoints (Legacy)

```
GET /api/get-dsa-companies/
  - Returns: Companies needing DSA skills

GET /api/company-analysis/<id>/
  - Company analysis data

GET /api/role-skills/<id>/
  - Skills required for AJAX
```

---

## 📁 CODE ORGANIZATION

### Directory Structure

```
skillgap_project/
│
├── skillgap_project/              # Project configuration
│   ├── __init__.py
│   ├── settings.py                # Django configuration
│   ├── urls.py                    # Main URL router
│   ├── asgi.py
│   ├── wsgi.py
│   └── __pycache__/
│
├── analyzer/                      # Main Django app
│   │
│   ├── models.py                  # 8+ database models
│   │   ├── StudentProfile
│   │   ├── Skill
│   │   ├── Company
│   │   ├── JobRole
│   │   ├── JobRoleSkill
│   │   ├── StudentSkill
│   │   ├── SkillGapAnalysis
│   │   ├── StudyPlan
│   │   ├── StudyPlanTask
│   │   ├── ResumeUpload
│   │   ├── CareerGapRecord
│   │   ├── IndustryTrend
│   │   └── LogEntry
│   │
│   ├── views.py                   # 35+ view functions
│   │   ├── Authentication (login, register, logout)
│   │   ├── Dashboard (student, admin)
│   │   ├── Skill Gap Analysis
│   │   ├── Company & Role Management
│   │   ├── Study Plans
│   │   ├── Resume Analysis
│   │   ├── Career Gap Analysis
│   │   ├── Analytics
│   │   └── Admin Functions
│   │
│   ├── urls.py                    # URL routing
│   │   ├── Auth URLs
│   │   ├── Student URLs
│   │   ├── Admin URLs
│   │   ├── API URLs
│   │   └── Error handlers
│   │
│   ├── admin.py                   # Django admin config
│   │   ├── StudentProfileAdmin
│   │   ├── SkillAdmin
│   │   ├── CompanyAdmin
│   │   ├── JobRoleAdmin
│   │   └── All others...
│   │
│   ├── apps.py                    # App configuration
│   │
│   ├── forms.py                   # Django forms
│   │   ├── CompanyForm
│   │   ├── JobRoleForm
│   │   ├── SkillForm
│   │   ├── StudyPlanForm
│   │   └── Others...
│   │
│   ├── skills_analyzer.py         # Core skill gap algorithm
│   │   └── class SkillGapAnalyzer
│   │
│   ├── career_gap_calculator.py   # Career prediction logic
│   │   └── class CareerGapCalculator
│   │
│   ├── resume_analyzer.py         # Resume parsing
│   │   └── class ResumeAnalyzer
│   │
│   ├── industry_trend_comparator.py # Market analysis
│   │   └── class TrendComparator
│   │
│   ├── placement_predictor.py     # Placement likelihood
│   │
│   ├── roadmap_generator.py       # Study plan generation
│   │
│   ├── migrations/                # Database migrations
│   │   ├── __init__.py
│   │   ├── 0001_initial.py
│   │   ├── 0002_*.py
│   │   └── ...
│   │
│   ├── management/                # Custom commands
│   │   ├── __init__.py
│   │   └── commands/
│   │       ├── create_superuser.py
│   │       ├── seed_companies.py
│   │       └── __init__.py
│   │
│   ├── templates/                 # HTML files
│   │   └── analyzer/
│   │       ├── base.html          # Base template with navbar
│   │       ├── home.html          # Landing page
│   │       ├── login.html         # Login page
│   │       ├── register.html      # Registration page
│   │       ├── dashboard.html     # Student dashboard
│   │       ├── admin_dashboard.html
│   │       ├── company_list.html
│   │       ├── company_detail.html
│   │       ├── select_role.html
│   │       ├── result.html        # Analysis results
│   │       ├── career_gap_dashboard.html
│   │       ├── study_plans_list.html
│   │       ├── study_plan_detail.html
│   │       ├── resume_upload.html
│   │       ├── resume_analysis.html
│   │       ├── matched_roles.html
│   │       ├── analytics_dashboard.html
│   │       ├── placement_prediction.html
│   │       ├── manage_companies.html
│   │       ├── manage_skills.html
│   │       ├── manage_job_roles.html
│   │       ├── manage_study_plans.html
│   │       ├── manage_resumes.html
│   │       ├── manage_industry_trends.html
│   │       ├── profile.html
│   │       ├── skill_history.html
│   │       └── user_dashboard.html
│   │
│   ├── static/                    # CSS, JS, images
│   │   └── analyzer/
│   │       ├── css/
│   │       │   └── style.css      # 1000+ lines
│   │       ├── js/
│   │       │   └── main.js
│   │       └── images/
│   │
│   └── __pycache__/
│
├── media/                         # User uploads
│   └── resumes/                   # Resume files
│
├── db.sqlite3                     # Database (SQLite)
│
├── manage.py                      # Django CLI
│
├── requirements.txt               # Dependencies
│
└── Documentation Files:
    ├── README.md
    ├── PROJECT_OVERVIEW.md
    ├── DATABASE_DESIGN.md
    ├── SETUP_INSTRUCTIONS.md
    ├── DEPLOYMENT_GUIDE.md
    ├── FOLDER_STRUCTURE.md
    ├── ARCHITECTURE_GUIDE.md (this file)
    ├── INTERVIEW_PREP_VIVA_QA.md
    └── ER_DIAGRAMS_FLOWCHARTS.md
```

### Code Flow Examples

#### Example 1: Login Flow
```
1. User visits http://localhost:8000/login/
2. Django routes to urls.py:
   path('login/', views.user_login, name='login')
3. urls.py calls view:
   views.user_login(request)
4. views.py processes:
   - GET: renders analyzer/templates/analyzer/login.html
   - POST: authenticates user
     - If valid: login() → redirect to dashboard
     - If invalid: show error message
5. Template displays:
   - Username input
   - Password input
   - Submit button
   - Error messages (if any)
```

#### Example 2: Skill Gap Analysis Flow
```
1. Student selects job role
   → POST request: /analyze-gap/
   
2. View: analyze_gap(request)
   - Fetch student's skills:
     student_skills = StudentSkill.objects.filter(student=student_profile)
   - Fetch role's required skills:
     role_skills = JobRoleSkill.objects.filter(job_role=job_role)
   
3. Call analysis algorithm:
   analyzer = SkillGapAnalyzer(student_skills, role_skills)
   result = analyzer.analyze()
   
4. Algorithm calculates:
   - matched_skills = intersection
   - missing_skills = difference
   - match_percentage = (matched / total) * 100
   
5. Save result:
   SkillGapAnalysis.objects.create(
     student=student_profile,
     job_role=job_role,
     matched_skills=result['matched'],
     missing_skills=result['missing'],
     match_percentage=result['percentage']
   )
   
6. Render result template:
   return render(request, 'analyzer/result.html', {
     'matched': matched_skills,
     'missing': missing_skills,
     'percentage': match_percentage
   })
   
7. Browser displays:
   - Matched skills (green)
   - Missing skills (red)
   - Match percentage (chart)
   - Recommended study plan
```

---

## 🔐 SECURITY IMPLEMENTATION

### Authentication Security

```python
# 1. Password Hashing
User.objects.create_user(username, email, password)
# Uses PBKDF2 algorithm by default (secure)

# 2. Session Management
SESSION_EXPIRE_AT_BROWSER_CLOSE = True
SESSION_COOKIE_AGE = 3600  # 1 hour

# 3. CSRF Protection (automatic)
# Add {% csrf_token %} in all forms

# 4. User Authentication Check
@login_required(login_url='analyzer:login')
def protected_view(request):
    pass  # Only logged-in users

# 5. Staff Check for Admin
@staff_member_required
def admin_view(request):
    pass  # Only staff/superuser
```

### Data Validation

```python
# 1. Model-level validation
class StudentProfile(models.Model):
    cgpa = models.FloatField(
        validators=[MinValueValidator(0), MaxValueValidator(10)]
    )

# 2. View-level validation
if password != confirm_password:
    messages.error(request, 'Passwords do not match')

# 3. Form-level validation
class RegistrationForm(forms.ModelForm):
    def clean_email(self):
        if User.objects.filter(email=self.cleaned_data['email']):
            raise ValidationError("Email already registered")
```

### SQL Injection Prevention

```python
# ❌ UNSAFE (vulnerable to SQL injection):
query = "SELECT * FROM users WHERE username = '" + username + "'"

# ✅ SAFE (Django ORM protects automatically):
user = User.objects.get(username=username)
# Django converts to parameterized query internally
```

---

## ⚡ PERFORMANCE OPTIMIZATION

### Database Query Optimization

```python
# ❌ INEFFICIENT (N+1 query problem):
companies = Company.objects.all()
for company in companies:
    roles = company.job_roles.all()  # Extra query per company

# ✅ EFFICIENT (prefetch related data):
companies = Company.objects.prefetch_related('job_roles')
# Only 2 queries total

# ✅ SELECT FOR OTHER EFFICIENCY:
companies = Company.objects.select_related('country')
# Joins related tables, faster for foreign keys
```

### Caching

```python
from django.views.decorators.cache import cache_page

@cache_page(60 * 5)  # Cache for 5 minutes
def company_list(request):
    return render(request, 'company_list.html')

# Cache skill analysis results
from django.core.cache import cache
key = f'gap_analysis_{student_id}_{role_id}'
result = cache.get(key)
if not result:
    result = analyze_gap(student, role)
    cache.set(key, result, 3600)  # Cache for 1 hour
```

### Index Optimization

```python
# Add database indexes for frequently queried fields
class Company(models.Model):
    name = models.CharField(max_length=200, db_index=True)
    code = models.CharField(max_length=20, unique=True)  # Auto-indexed
```

---

## 📊 TESTING

### Unit Tests

```python
# analyzer/tests.py

from django.test import TestCase
from .models import Skill, Company, JobRole

class SkillModelTest(TestCase):
    def setUp(self):
        self.skill = Skill.objects.create(
            name='Python',
            category='Backend'
        )
    
    def test_skill_creation(self):
        self.assertEqual(self.skill.name, 'Python')
    
    def test_skill_string_representation(self):
        self.assertEqual(str(self.skill), 'Python (Backend)')

class SkillGapAnalysisTest(TestCase):
    def test_skill_gap_calculation(self):
        # Test skill gap algorithm
        pass

# Run tests:
# python manage.py test analyzer
```

---

## 🚀 SCALABILITY

### For 1,000+ Students:
1. Switch to PostgreSQL (better for concurrent users)
2. Add database indexes
3. Implement caching (Redis)
4. Use Celery for async tasks
5. Deploy multiple app servers (load balancing)

### For 100,000+ Students:
1. Microservices architecture
2. Separate databases for each service
3. API gateway
4. Message queue (RabbitMQ)
5. Search engine (Elasticsearch) for skills
6. CDN for static files

---

**Continue reading:** See DEPLOYMENT_GUIDE.md for setup instructions.
