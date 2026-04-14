"""
RESUME_ANALYZER.PY - Extract Skills from Resume PDFs
======================================================

Uses PyPDF2 for text extraction and NLP for skill identification.
Future: Can integrate spaCy or ML models for better extraction.
"""

import json
import re
from django.utils import timezone
from django.db.models import Q
from datetime import datetime
from .models import (
    Skill, JobRole, JobRoleSkill, IndustryTrend, CareerGapRecord,
    StudentProfile, StudentSkill
)
from .career_gap_calculator import CareerGapCalculator


class ResumeAnalyzer:
    """
    Analyzes resume PDFs to extract skills.
    
    Usage:
        analyzer = ResumeAnalyzer(resume_object)
        analyzer.extract_and_analyze()
    """
    
    # Known skill keywords for extraction
    SKILL_KEYWORDS = {
        # Programming Languages
        'python': 'Python',
        'java': 'Java',
        'javascript': 'JavaScript',
        'js': 'JavaScript',
        'csharp': 'C#',
        'c++': 'C++',
        'cpp': 'C++',
        'php': 'PHP',
        'ruby': 'Ruby',
        'golang': 'Go',
        'go': 'Go',
        'rust': 'Rust',
        'kotlin': 'Kotlin',
        'swift': 'Swift',
        'scala': 'Scala',
        
        # Web Frameworks
        'django': 'Django',
        'flask': 'Flask',
        'fastapi': 'FastAPI',
        'react': 'React',
        'vue': 'Vue.js',
        'angular': 'Angular',
        'nodejs': 'Node.js',
        'node.js': 'Node.js',
        'express': 'Express',
        'nextjs': 'Next.js',
        'nuxt': 'Nuxt.js',
        'spring': 'Spring',
        'rails': 'Rails',
        'laravel': 'Laravel',
        'dotnet': '.NET',
        '.net': '.NET',
        
        # Databases
        'sql': 'SQL',
        'mysql': 'MySQL',
        'postgresql': 'PostgreSQL',
        'postgres': 'PostgreSQL',
        'mongodb': 'MongoDB',
        'firebase': 'Firebase',
        'dynamodb': 'DynamoDB',
        'cassandra': 'Cassandra',
        'redis': 'Redis',
        'elasticsearch': 'Elasticsearch',
        'sqlite': 'SQLite',
        'oracle': 'Oracle',
        'mssql': 'MSSQL',
        
        # DevOps & Cloud
        'docker': 'Docker',
        'kubernetes': 'Kubernetes',
        'aws': 'AWS',
        'gcp': 'GCP',
        'azure': 'Azure',
        'heroku': 'Heroku',
        'jenkins': 'Jenkins',
        'gitlab': 'GitLab',
        'github': 'GitHub',
        'git': 'Git',
        'terraform': 'Terraform',
        'ansible': 'Ansible',
        'nginx': 'Nginx',
        'apache': 'Apache',
        
        # Data Science
        'pandas': 'Pandas',
        'numpy': 'NumPy',
        'scikit': 'Scikit-learn',
        'sklearn': 'Scikit-learn',
        'tensorflow': 'TensorFlow',
        'keras': 'Keras',
        'pytorch': 'PyTorch',
        'matplotlib': 'Matplotlib',
        'seaborn': 'Seaborn',
        'ml': 'Machine Learning',
        'machine learning': 'Machine Learning',
        'ai': 'AI',
        'artificial intelligence': 'AI',
        'nlp': 'NLP',
        'cv': 'Computer Vision',
        
        # Frontend
        'html': 'HTML',
        'css': 'CSS',
        'sass': 'SASS',
        'less': 'LESS',
        'webpack': 'Webpack',
        'babel': 'Babel',
        'graphql': 'GraphQL',
        'rest api': 'REST API',
        'restapi': 'REST API',
        'bootstrap': 'Bootstrap',
        'tailwind': 'Tailwind CSS',
        'material': 'Material-UI',
        
        # Testing
        'pytest': 'pytest',
        'unittest': 'unittest',
        'jest': 'Jest',
        'mocha': 'Mocha',
        'jasmine': 'Jasmine',
        'selenium': 'Selenium',
        'testing': 'Testing',
        'qa': 'QA',
        
        # Soft Skills
        'communication': 'Communication',
        'teamwork': 'Teamwork',
        'leadership': 'Leadership',
        'problem solving': 'Problem Solving',
        'analytical': 'Analytical Skills',
        'time management': 'Time Management',
        'project management': 'Project Management',
    }
    
    def __init__(self, resume_object):
        """Initialize with a ResumeUpload model instance."""
        self.resume = resume_object
        self.skill_matches = {}
    
    def extract_and_analyze(self):
        """
        Main method: Extract text and analyze for skills.
        Updates the resume model with results.
        """
        try:
            # Step 1: Extract text from PDF
            self._extract_text_from_file()
            
            # Step 2: Extract skills from the text
            self._extract_skills_from_text()
            
            # Step 3: Save results to database
            self._save_results()
            
        except Exception as e:
            self.resume.processing_error = str(e)
            self.resume.save()
            raise
    
    def _extract_text_from_file(self):
        """Extract text from PDF/DOC file."""
        try:
            # Try to use Python PDF extraction
            if self.resume.resume_file.name.lower().endswith('.pdf'):
                self._extract_from_pdf()
            elif self.resume.resume_file.name.lower().endswith(('.doc', '.docx')):
                self._extract_from_doc()
            else:
                # Fallback: Read as text
                self.resume.extracted_text = self.resume.resume_file.read().decode('utf-8', errors='ignore')
        
        except Exception as e:
            # If extraction fails, use placeholder
            self.resume.extracted_text = f"Could not extract text: {str(e)}"
    
    def _extract_from_pdf(self):
        """Extract text from PDF using PyPDF2."""
        try:
            from PyPDF2 import PdfReader
            from io import BytesIO
            
            # Read file content
            file_content = BytesIO(self.resume.resume_file.read())
            pdf_reader = PdfReader(file_content)
            
            # Extract text from all pages
            extracted_text = ""
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                extracted_text += page.extract_text() + "\n"
            
            self.resume.extracted_text = extracted_text
        
        except ImportError:
            # PyPDF2 not installed - use placeholder
            self.resume.extracted_text = "PDF extraction not available. Please install PyPDF2."
    
    def _extract_from_doc(self):
        """Extract text from DOC/DOCX using python-docx."""
        try:
            from docx import Document
            from io import BytesIO
            
            file_content = BytesIO(self.resume.resume_file.read())
            doc = Document(file_content)
            
            extracted_text = ""
            for paragraph in doc.paragraphs:
                extracted_text += paragraph.text + "\n"
            
            self.resume.extracted_text = extracted_text
        
        except ImportError:
            self.resume.extracted_text = "DOCX extraction not available. Please install python-docx."
    
    def _extract_skills_from_text(self):
        """
        Extract skills from the extracted text.
        Simple keyword matching; can be enhanced with NLP.
        """
        if not self.resume.extracted_text:
            self.skill_matches = {}
            return
        
        # Convert text to lowercase for matching
        text_lower = self.resume.extracted_text.lower()
        
        # Search for skill keywords
        for keyword, skill_name in self.SKILL_KEYWORDS.items():
            if keyword in text_lower:
                # Calculate a confidence score (simple: 0.7-0.9)
                # In production, use ML for better confidence
                confidence = 0.7 + (text_lower.count(keyword) * 0.05)
                confidence = min(confidence, 0.99)  # Cap at 0.99
                
                if skill_name not in self.skill_matches:
                    self.skill_matches[skill_name] = confidence
                else:
                    # If skill found multiple times, increase confidence
                    self.skill_matches[skill_name] = min(
                        self.skill_matches[skill_name] + 0.05,
                        0.99
                    )

        # Trigger structured review after skill extraction
        self.perform_structured_review()
 
        # Sort by confidence score
        self.skill_matches = dict(sorted(
            self.skill_matches.items(),
            key=lambda x: x[1],
            reverse=True
        ))
    
    def _save_results(self):
        """Save extracted skills to database."""
        self.resume.extracted_skills_json = self.skill_matches
        self.resume.processed = True
        self.resume.processed_date = timezone.now()
        self.resume.save()
    
    def get_matched_skills(self):
        """Return extracted skills and their confidence scores."""
        return self.skill_matches
    
    def get_top_skills(self, limit=10):
        """Get top N matched skills."""
        skills_list = list(self.skill_matches.items())
        return skills_list[:limit]

    def detect_resume_field(self, text_lower):
        """Detect primary field: Frontend, Backend, Data Science, Fullstack, etc."""
        frontend_keywords = ['react', 'vue', 'angular', 'html', 'css', 'javascript', 'frontend', 'ui/ux', 'tailwind', 'bootstrap']
        backend_keywords = ['django', 'flask', 'python', 'java', 'node', 'sql', 'database', 'backend', 'api']
        data_keywords = ['pandas', 'numpy', 'machine learning', 'data science', 'ml', 'ai', 'sql']
        devops_keywords = ['docker', 'kubernetes', 'aws', 'devops', 'ci/cd', 'terraform']
        
        frontend_score = sum(1 for kw in frontend_keywords if kw in text_lower)
        backend_score = sum(1 for kw in backend_keywords if kw in text_lower)
        data_score = sum(1 for kw in data_keywords if kw in text_lower)
        devops_score = sum(1 for kw in devops_keywords if kw in text_lower)
        
        scores = {'Frontend': frontend_score, 'Backend': backend_score, 'Data': data_score, 'DevOps': devops_score}
        return max(scores, key=scores.get)

    def perform_structured_review(self, graduation_year=None, current_year=None, user_skills=None, degree=None, projects=None, experience=None):
        """Full 12-section structured resume review EXACTLY matching spec. Handles both PDF and manual inputs."""

        # Get data from resume or manual params
        if self.resume.student:
            student = self.resume.student
            grad_year = graduation_year or student.graduation_year
            user_skills_list = user_skills or [k for k, v in self.skill_matches.items()]
            degree = degree or student.department  # Map to degree
        else:
            grad_year = graduation_year or 2024
            user_skills_list = user_skills or list(self.skill_matches.keys())
        
        curr_year = current_year or datetime.now().year
        text_lower = (self.resume.extracted_text or '').lower()
        num_skills = len(self.skill_matches)
        
        # 1. Overall Resume Rating
        if num_skills < 5:
            rating = 'Weak'
            score = max(2, num_skills * 1)
        elif num_skills < 10:
            rating = 'Average'
            score = 5 + num_skills // 2
        else:
            rating = 'Good'
            score = min(9, 7 + num_skills // 5)
        overall_rating = f"{rating} ({score}/10)"
        
        # 2. Career Gap Analysis
        gap_years = curr_year - grad_year
        gap_impact = 'Minimal impact for freshers' if gap_years < 1 else f"Moderate impact ({gap_years} years); focus on recent projects" if gap_years < 3 else f"Significant impact ({gap_years} years); emphasize recent upskilling"
        career_gap = f"{gap_years} years"
        
        # 3. Resume Summary
        resume_summary = f"Resume shows {rating.lower()} quality with {num_skills} extracted skills in {self.detect_resume_field(text_lower)} field. {gap_impact.split(';')[0]}. Strong foundation needs targeted improvements for competitive roles."
        
        # 4. Strengths (use existing logic + inputs)
        has_projects = bool(projects) or bool(re.search(r'projects?', text_lower))
        has_exp = bool(experience) or bool(re.search(r'experience|intern', text_lower))
        strengths = [
            f"Identified {num_skills} relevant technical skills",
            f"Clear academic background: {degree}" if degree else "Academic info present"
        ]
        if has_projects: strengths.append("Practical projects demonstrated")
        if has_exp: strengths.append("Work experience highlighted")
        top_skills = list(self.skill_matches.keys())[:3]
        if top_skills: strengths.append(f"Key strengths: {', '.join(top_skills)}")
        strengths = strengths[:5]
        
        # 5. Weaknesses
        weaknesses = []
        if num_skills < 8: weaknesses.append("Limited technical skills (add 5-10 more)")
        if gap_years > 2: weaknesses.append(f"Career gap of {gap_years} years visible")
        if not has_projects: weaknesses.append("Missing projects section")
        if not has_exp: weaknesses.append("No professional experience listed")
        weaknesses.append("May lack quantifiable achievements (add metrics like 'X users, Y% growth')")
        weaknesses = weaknesses[:5]
        
        # 6. Skill Gap Analysis - Compare vs industry/job roles
        # High-demand skills from trends (>70%)
        high_demand_skills = [s.name for s in Skill.objects.filter(
            industry_trends__demand_percentage__gt=70
        ).distinct()][:20]
        
        # User's skills set
        user_skills_set = set(user_skills_list)
        
        missing_tech = [s for s in high_demand_skills[:10] if s.lower() not in [sk.lower() for sk in user_skills_set]]
        missing_tech = missing_tech[:5]
        
        missing_soft = ['Communication', 'Teamwork', 'Problem Solving', 'Time Management']
        user_soft = [s for s in user_skills_set if any(soft.lower() in s.lower() for soft in missing_soft)]
        missing_soft_skills = [s for s in missing_soft if s not in user_soft][:3]
        
        # 7. Suitable Job Roles - Query fresher roles matching field/top skills
        field = self.detect_resume_field(text_lower)
        top_user_skills = user_skills_list[:3]
        
        suitable_roles = JobRole.objects.filter(
            required_experience=0  # Fresher
        ).select_related('company').prefetch_related('required_skills__skill')[:5]
        
        # Score roles by skill match
        scored_roles = []
        for role in suitable_roles:
            role_skills = [rs.skill.name.lower() for rs in role.required_skills.all()]
            match_count = sum(1 for us in top_user_skills if any(us.lower() in rs for rs in role_skills))
            if match_count > 0:
                scored_roles.append({
                    'title': role.title,
                    'company': role.company.name,
                    'why_fits': f"Matches {match_count}/{len(role_skills)} skills ({', '.join(top_user_skills[:match_count])})",
                    'key_skills': [rs.skill.name for rs in role.required_skills.all()[:4]]
                })
        suitable_roles_final = scored_roles[:3] or [{'title': 'Junior Developer', 'company': 'Various', 'why_fits': 'Entry-level fit', 'key_skills': ['Python', 'Git', 'SQL']}]
        
        # 8. Resume Improvement Suggestions
        resume_improvements = [
            "Add/reorganize into standard sections: Summary, Skills, Experience, Projects, Education",
            f"Address {gap_years}-year gap with 'Recent Projects' or 'Upskilling' section",
            "Quantify achievements: 'Increased efficiency 40%' instead of 'Improved process'",
            "Tailor keywords from job descriptions (ATS-friendly)",
            "1-page format, consistent fonts, ample white space"
        ]
        
        # 9. Skills Improvement (8 high-demand)
        skills_improve = high_demand_skills[:5] + ['Git', 'Docker', 'AWS Basics', 'Problem Solving']
        skills_improve = [s for s in skills_improve if s.lower() not in [sk.lower() for sk in user_skills_set]][:8]
        
        # 10. Project Suggestions (enhance existing)
        field_projects = {
            'Frontend': [
                {'title': 'E-commerce Dashboard (React)', 'description': 'Full CRUD dashboard with charts, auth, responsive design. Tech: React, Tailwind, Chart.js'},
                {'title': 'Real-time Chat App', 'description': 'Chat with auth, typing indicators. Tech: React, Firebase RTDB'},
                {'title': 'Portfolio Site', 'description': 'Personal site with projects showcase, blog. Tech: Next.js, MDX'}
            ],
            'Backend': [
                {'title': 'Task Manager API', 'description': 'Full REST API with auth, CRUD. Tech: Django/FastAPI, PostgreSQL, JWT'},
                {'title': 'Blog Platform', 'description': 'Multi-user blog API. Tech: FastAPI, Docker, Redis'}
            ]
        }.get(field, [{'title': 'Portfolio API', 'description': 'REST API for personal projects showcase.'}])
        projects_suggestions = field_projects[:3]
        
        # 11. 60-Day Improvement Plan
        day60_plan = {
            'weeks_1_2': 'Profile review + 2 core skills (React/Python/SQL). Complete 1 mini-project.',
            'weeks_3_4': 'Build 2 medium projects. Deploy to GitHub/Netlify/Heroku. Update resume.',
            'weeks_5_8': 'Apply 50+ jobs. Practice interviews (LeetCode, mock). Network on LinkedIn.'
        }
        
        # 12. Final Verdict
        job_ready = score >= 7 and gap_years < 2 and num_skills >= 8
        most_important = 'Build 2-3 portfolio projects' if not has_projects else f'Learn top {len(missing_tech)} missing skills'
        
        # EXACT OUTPUT FORMAT
        review_data = {
            'overall_rating': overall_rating,
            '1_overall_rating': overall_rating,
            'career_gap': career_gap,
            '2_career_gap': career_gap,
            'summary': resume_summary,
            '3_summary': resume_summary,
            'strengths': strengths,
            '4_strengths': strengths,
            'weaknesses': weaknesses,
            '5_weaknesses': weaknesses,
            'missing_tech_skills': missing_tech,
            'missing_soft_skills': missing_soft_skills,
            'suitable_roles': suitable_roles_final,
            '7_suitable_roles': suitable_roles_final,
            'resume_improvements': resume_improvements,
            '8_resume_improvements': resume_improvements,
            'skills_improve': skills_improve,
            '9_skills_improve': skills_improve,
            'projects': projects_suggestions,
            'project_suggestions': projects_suggestions,
            'day60_plan': day60_plan,
            'job_ready': job_ready,
            '12_job_ready': job_ready,
            'most_important': most_important,
            'gap_years': gap_years,
            'detected_field': field,
            'num_skills': num_skills
        }
        
        self.resume.structured_review_json = review_data
        self.resume.save()
        return review_data

    def analyze_manual(self, resume_text, grad_year, curr_year, skills_str, degree, projects_str, experience_str):
        """Manual analysis entrypoint for text inputs."""
        self.resume.extracted_text = resume_text
        # Mock skill extraction from skills_str
        self.skill_matches = {s.strip(): 0.9 for s in skills_str.split(',') if s.strip()}
        self.perform_structured_review(grad_year, curr_year, list(self.skill_matches.keys()), degree, projects_str, experience_str)
        return self.get_review_data()

    def get_review_data(self):
        """Get structured review data for template."""
        if hasattr(self, '_review_cache'):
            return self._review_cache
        review = self.resume.structured_review_json or {}
        self._review_cache = review
        return review
