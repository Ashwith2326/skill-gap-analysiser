# SETUP INSTRUCTIONS - Step-by-Step

## 🚀 Complete Setup Guide for Skill Gap Analyzer

### PREREQUISITES

Before starting, ensure you have:
- Windows 10/11 or macOS/Linux
- Python 3.8+ installed ([Download](https://www.python.org/downloads/))
- Git (optional, for version control)
- A text editor (VS Code recommended)
- Command prompt/Terminal

---

## STEP 1: Create Project Directory

```bash
# Navigate to where you want the project
cd Desktop/projects

# Create project folder
mkdir skill_gap_analyzer
cd skill_gap_analyzer

# Create virtual environment (IMPORTANT!)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate

# macOS/Linux:
source venv/bin/activate
```

**Why virtual environment?**
- Isolates project dependencies
- Prevents conflicts with system Python
- Different projects can use different versions

---

## STEP 2: Install Django

```bash
# With virtual environment activated:
pip install django

# Verify installation
python -m django --version
# Should output: 4.x.x or 5.x.x
```

---

## STEP 3: Create Django Project

```bash
# Create project structure
django-admin startproject skillgap_project .

# Create app
python manage.py startapp analyzer

# Create folders for templates and static files
mkdir analyzer/templates
mkdir analyzer/templates/analyzer
mkdir analyzer/static
mkdir analyzer/static/analyzer
mkdir analyzer/static/analyzer/css
```

---

## STEP 4: Copy Project Files

Copy all the files from this guide into your project:

```
skillgap_project/
├── skillgap_project/
│   ├── settings.py          (Copy from guide)
│   ├── urls.py              (Copy from guide)
│   ├── wsgi.py              (Keep auto-generated)
│   └── asgi.py              (Keep auto-generated)
├── analyzer/
│   ├── models.py            (Copy from guide)
│   ├── views.py             (Copy from guide)
│   ├── urls.py              (Copy from guide)
│   ├── admin.py             (Copy from guide)
│   ├── apps.py              (Keep auto-generated)
│   ├── templates/analyzer/
│   │   ├── base.html
│   │   ├── register.html
│   │   ├── login.html
│   │   ├── dashboard.html
│   │   ├── select_role.html
│   │   └── result.html
│   ├── static/analyzer/css/
│   │   └── style.css
│   └── skills_analyzer.py   (Copy from guide)
└── manage.py
```

---

## STEP 5: Run Migrations

Migrations create database tables based on models.

```bash
# Create migrations for changes
python manage.py makemigrations

# Apply migrations to database
python manage.py migrate

# You should see:
# Running migrations:
#   Applying contenttypes.0001_initial... OK
#   Applying auth.0001_initial... OK
#   ...
```

---

## STEP 6: Create Superuser (Admin Account)

```bash
python manage.py createsuperuser

# You'll be prompted:
# Username: admin
# Email: admin@example.com
# Password: ******
# Password (again): ******
```

Save these credentials - you'll use them to login to admin panel.

---

## STEP 7: Create Sample Data

### Option A: Using Django Admin (GUI - Recommended)

```bash
# Start development server
python manage.py runserver

# Visit: http://localhost:8000/admin/
# Login with superuser credentials

# Add data through admin interface:
# 1. Companies → Add TCS, Infosys, Wipro
# 2. Skills → Add Python, Django, MySQL, Git, AWS, etc.
# 3. Job Roles → Add Junior Developer, Senior Developer
# 4. Job Role Skills → Assign skills to roles with proficiency
# 5. Learning Resources → Add Udemy, YouTube links for each skill
```

### Option B: Using Django Shell (Script)

Create `populate_data.py` in project root:

```python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'skillgap_project.settings')
django.setup()

from analyzer.models import Company, Skill, JobRole, JobRoleSkill, LearningResource

# Create Companies
tcs = Company.objects.create(
    name='Tata Consultancy Services',
    code='TCS',
    description='Global IT services company',
    headquarters='Mumbai',
    established_year=1968
)

# Create Skills
python_skill = Skill.objects.create(
    name='Python',
    category='Backend',
    description='Programming language for backend development',
    difficulty_level='Intermediate'
)

# Create Job Roles
junior_dev = JobRole.objects.create(
    company=tcs,
    title='Junior Python Developer',
    description='Develop backend APIs using Python',
    required_experience=0,
    salary_range='3.5-4.5 LPA'
)

# Assign skills to roles
JobRoleSkill.objects.create(
    job_role=junior_dev,
    skill=python_skill,
    proficiency_level='Intermediate',
    is_mandatory=True
)

# Add learning resources
LearningResource.objects.create(
    skill=python_skill,
    title='Python Official Tutorial',
    resource_type='Documentation',
    url='https://docs.python.org/3/tutorial/',
    is_free=True,
    estimated_hours=20
)

print("✅ Sample data created successfully!")
```

Run it:
```bash
python populate_data.py
```

---

## STEP 8: Run Development Server

```bash
python manage.py runserver

# Output should show:
# Watching for file changes with StatReloader
# Starting development server at http://127.0.0.1:8000/
# Quit the server with CONTROL-C.
```

Visit: **http://localhost:8000/**

---

## STEP 9: Test the Application

### User Registration:
1. Go to http://localhost:8000/register/
2. Fill in details
3. Submit

### User Login:
1. Go to http://localhost:8000/login/
2. Enter credentials
3. You're logged in!

### Select Skills:
1. Visit http://localhost:8000/dashboard/
2. Choose your current skills
3. Set proficiency levels

### Analyze Skills:
1. Go to http://localhost:8000/select-role/
2. Choose a company and job role
3. See your skill gap report!

---

## TROUBLESHOOTING

### Error: "ModuleNotFoundError: No module named 'django'"
**Solution:** Activate virtual environment and install Django
```bash
venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux
pip install django
```

### Error: "No such table: analyzer_studentprofile"
**Solution:** Run migrations
```bash
python manage.py migrate
```

### Error: "No module named 'analyzer.models'"
**Solution:** Ensure models.py is in analyzer folder
```bash
python manage.py makemigrations analyzer
python manage.py migrate
```

### Error: "Static files not loading (CSS not applied)"
**Solution:** Collect static files
```bash
python manage.py collectstatic --noinput
```

### Admin panel shows "page not found"
**Solution:** Ensure urls.py has admin path:
```python
path('admin/', admin.site.urls),
```

---

## NEXT STEPS

1. **Add more sample data** through admin panel
2. **Test all features** (register, login, skill selection, analysis)
3. **Customize UI** - modify CSS in style.css
4. **Add more reports** - extend result.html
5. **Deploy to production** - use Heroku or PythonAnywhere

---

## COMMON COMMANDS

```bash
# Start server
python manage.py runserver

# Make migrations
python manage.py makemigrations

# Migrate database
python manage.py migrate

# Access shell
python manage.py shell

# Create superuser
python manage.py createsuperuser

# Collect static files (for production)
python manage.py collectstatic

# Run tests
python manage.py test

# Reset database (WARNING: Deletes all data)
python manage.py flush
```

---

## PROJECT STRUCTURE (Final)

```
skill_gap_analyzer/
├── venv/                          (Virtual environment)
├── skillgap_project/
│   ├── skillgap_project/
│   │   ├── __init__.py
│   │   ├── settings.py
│   │   ├── urls.py
│   │   ├── asgi.py
│   │   ├── wsgi.py
│   ├── analyzer/
│   │   ├── migrations/
│   │   ├── templates/analyzer/
│   │   │   ├── base.html
│   │   │   ├── register.html
│   │   │   ├── login.html
│   │   │   ├── dashboard.html
│   │   │   ├── select_role.html
│   │   │   └── result.html
│   │   ├── static/analyzer/css/
│   │   │   └── style.css
│   │   ├── __init__.py
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── forms.py
│   │   ├── skills_analyzer.py
│   │   └── tests.py
│   ├── manage.py
│   ├── db.sqlite3              (Database file)
│   └── requirements.txt
└── README.md
```

---

## REQUIREMENTS.TXT

Create `requirements.txt` in project root:

```
Django==4.2.0
```

To install from requirements:
```bash
pip install -r requirements.txt
```

---

## DEPLOYMENT CHECKLIST

Before going live:
- [ ] Set DEBUG = False in settings.py
- [ ] Generate strong SECRET_KEY
- [ ] Set ALLOWED_HOSTS to your domain
- [ ] Use PostgreSQL instead of SQLite
- [ ] Enable HTTPS/SSL
- [ ] Set up environment variables
- [ ] Run security checks: `python manage.py check --deploy`
- [ ] Use production WSGI server (Gunicorn)
- [ ] Set up backup strategy
- [ ] Monitor and log errors

---

## USEFUL RESOURCES

- Django Documentation: https://docs.djangoproject.com/
- Django Tutorial: https://www.djangoproject.com/start/
- Python: https://www.python.org/doc/
- SQLite: https://www.sqlite.org/docs.html

---

## SUPPORT

For issues:
1. Check error message carefully
2. Google the error
3. Check Django documentation
4. Ask in Django Forum: https://forum.djangoproject.com/

**Happy Coding! 🎉**

