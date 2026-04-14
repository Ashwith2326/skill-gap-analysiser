"""
CAREER_GAP_CALCULATOR.PY
========================
Calculates the gap between graduation year and current industry expectations.

Purpose:
- Calculate years since graduation
- Track skill evolution since graduation year
- Assess skill degradation
- Provide career gap report
"""

from datetime import datetime
from .models import StudentProfile, IndustryTrend, Skill, Company, JobRole, JobRoleSkill


class CareerGapCalculator:
    """
    Calculate career gaps considering:
    1. Time since graduation
    2. Skill evolution since graduation year
    3. Industry trend changes
    4. Student's upskilling efforts
    
    Usage:
        calculator = CareerGapCalculator(student_profile)
        report = calculator.generate_career_gap_report()
    """
    
    def __init__(self, student_profile):
        self.student = student_profile
        self.current_year = datetime.now().year
        self.grad_year = student_profile.graduation_year
        self.years_gap = self.current_year - self.grad_year
    
    def calculate_years_gap(self):
        """
        Calculate simple years since graduation.
        
        Example:
            Graduated 2022, Current year 2024 → 2 years gap
        """
        return self.years_gap
    
    def calculate_skill_evolution_gap(self):
        """
        Calculate how much skills have evolved since graduation.
        
        Returns:
            dict: {
                'total_skills_evolved': int,
                'new_emerging_skills': list,
                'declining_skills': list,
                'skill_evolution_percentage': float
            }
        """
        try:
            # Get skills current in graduation year
            grad_trends = IndustryTrend.objects.filter(year=self.grad_year)
            current_trends = IndustryTrend.objects.filter(year=self.current_year)
            
            grad_skills = set(t.skill.id for t in grad_trends)
            current_skills = set(t.skill.id for t in current_trends)
            
            # Calculate differences
            new_skills = current_skills - grad_skills  # Emerged after graduation
            removed_skills = grad_skills - current_skills  # No longer needed
            
            return {
                'total_skills_evolved': len(current_skills) - len(grad_skills),
                'new_emerging_skills': list(new_skills),
                'declining_skills': list(removed_skills),
                'skill_evolution_percentage': (
                    (len(new_skills) / len(current_skills)) * 100
                    if current_skills else 0
                )
            }
        except Exception as e:
            return {
                'error': str(e),
                'total_skills_evolved': 0,
                'new_emerging_skills': [],
                'declining_skills': [],
                'skill_evolution_percentage': 0
            }
    
    def calculate_skill_degradation(self):
        """
        Calculate how much student's skills have degraded.
        
        Formula:
        - Tech skills degrade ~2.5% per year of inactivity
        - Average calculated based on years gap
        
        Returns:
            float: Estimated degradation percentage (0-100)
        """
        # Base degradation rate per year
        degradation_rate = 2.5  # % per year
        
        # Estimate total degradation
        estimated_degradation = self.years_gap * degradation_rate
        
        # Cap at 100%
        return min(estimated_degradation, 100)
    
    def generate_career_gap_report(self):
        """
        Generate comprehensive career gap analysis matching exact OUTPUT FORMAT.
        
        Returns:
            dict: Structured report with sections 1-7
        """
        years_gap = self.calculate_years_gap()
        evolution = self.calculate_skill_evolution_gap()
        degradation = self.calculate_skill_degradation()
        readiness_score = max(0, 100 - degradation)
        
        # Query real skills from DB for MNC/Product
        mnc_skills_raw = JobRoleSkill.objects.filter(
            job_role__company__company_type='MNC'
        ).select_related('skill').values('skill__name', 'skill__category', 'proficiency_level').distinct()[:12]
        product_skills_raw = JobRoleSkill.objects.filter(
            job_role__company__company_type='Product_based'
        ).select_related('skill').values('skill__name', 'skill__category', 'proficiency_level').distinct()[:12]
        
        # Format lists
        mnc_skills = [
            f"{s['skill__name']} ({s['proficiency_level']})"
            for s in mnc_skills_raw
        ]
        product_skills = [
            f"{s['skill__name']} ({s['proficiency_level']})"
            for s in product_skills_raw
        ]
        
        # Fallback if no data
        if not mnc_skills:
            mnc_skills = [
                "Java/Python Programming (Intermediate)",
                "SQL/Database Basics (Intermediate)",
                "Git Version Control (Basic)",
                "Linux Commands (Basic)",
                "Communication Skills (Intermediate)",
                "Problem Solving (Basic)"
            ]
        if not product_skills:
            product_skills = [
                "Data Structures & Algorithms (Expert)",
                "System Design Basics (Intermediate)",
                "Advanced Python/Java (Expert)",
                "Databases (Advanced)",
                "System Scalability (Intermediate)",
                "Concurrency (Intermediate)"
            ]
        
        # 6-8 Recommended skills grouped
        recommended_skills = {
            "Core Skills": ["Python/Java Programming", "Data Structures Basics", "SQL"],
            "Advanced Skills": ["DSA (LeetCode)", "System Design", "OOP Advanced"],
            "Tools": ["Git", "Docker", "Linux", "AWS Basics", "Postman"]
        }
        top_3 = ["DSA", "Python", "System Design"]
        
        # Gap-based impact
        if years_gap <= 1:
            impact = "You're in a good position! Recent graduates have excellent hiring chances. Focus on building strong fundamentals to stay competitive."
            path_recommendation = "Product-based companies (higher package potential)"
        elif years_gap <= 3:
            impact = "2-3 year gap needs improvement but completely recoverable. Many companies value skills over continuous employment. Focus on upskilling."
            path_recommendation = "MNC/Service-based first, then product companies"
        else:
            impact = "4+ years gap requires high focus but is absolutely surmountable. Skills > Experience in tech. Start with MNCs for entry."
            path_recommendation = "MNC companies (easier entry)"
        
        # Learning plan
        learning_plan = {
            "Step 1": "Learn basics (programming, fundamentals) - 4 weeks",
            "Step 2": "Learn one technology (Web Dev/Python/Data) - 4 weeks", 
            "Step 3": "Build 2-3 projects & GitHub portfolio - 2 weeks",
            "Step 4": "Practice interviews & start applying - ongoing"
        }
        
        final_advice = "Your career gap can be completely overcome with focused skill-building! Tech companies hire based on what you can do today, not your timeline. Thousands have made comebacks stronger. Start today - consistency wins!"
        
        return {
            # Existing
            'years_since_graduation': years_gap,
            'graduation_year': self.grad_year,
            'current_year': self.current_year,
            'skill_evolution': evolution,
            'estimated_skill_degradation': degradation,
            'risk_assessment': self._assess_risk(years_gap, degradation),
            'career_stage': self._determine_career_stage(years_gap),
            'recommendations': self._generate_recommendations(years_gap, evolution, degradation),
            # NEW STRUCTURED OUTPUT
            'career_gap': f"You have a {years_gap}-year career gap",
            'impact': impact,
            'mnc_skills': mnc_skills,
            'product_skills': product_skills,
            'recommended_skills': recommended_skills,
            'top_3_skills': top_3,
            'readiness_score': round(readiness_score, 1),
            'recommended_path': path_recommendation,
            'learning_plan': learning_plan,
            'final_advice': final_advice
        }
    
    def _assess_risk(self, years_gap, degradation):
        """Assess career gap risk level."""
        if years_gap <= 0.5 and degradation < 10:
            return {
                'level': 'LOW',
                'icon': '✅',
                'message': 'Recently graduated - Fresh with current skills',
                'color': '#00CC00'
            }
        elif years_gap <= 1 and degradation < 25:
            return {
                'level': 'MEDIUM',
                'icon': '⚠️',
                'message': '1 year out - Some upskilling needed',
                'color': '#99CC00'
            }
        elif years_gap <= 2 and degradation < 50:
            return {
                'level': 'HIGH',
                'icon': '❌',
                'message': '2 years out - Significant upskilling required',
                'color': '#FF9900'
            }
        else:
            return {
                'level': 'CRITICAL',
                'icon': '🔴',
                'message': '2+ years out - Urgent upskilling needed',
                'color': '#CC0000'
            }
    
    def _determine_career_stage(self, years_gap):
        """Determine current career stage."""
        if years_gap < 0.5:
            return 'FRESH_GRADUATE'
        elif years_gap < 1:
            return 'EARLY_CAREER'
        elif years_gap < 2:
            return 'AT_RISK_GAP'
        else:
            return 'SIGNIFICANT_GAP'
    
    def _generate_recommendations(self, years_gap, evolution, degradation):
        """Generate specific recommendations."""
        recs = []
        
        # Recommendation 1: Emerging skills
        new_skills_count = len(evolution.get('new_emerging_skills', []))
        if new_skills_count > 0:
            recs.append({
                'priority': 1,
                'title': f'🚀 Learn {new_skills_count} Emerging Skills',
                'description': 'These skills emerged after your graduation and are now in high demand',
                'count': new_skills_count
            })
        
        # Recommendation 2: Skill refresh
        if degradation > 30:
            recs.append({
                'priority': 2,
                'title': '🔄 Refresh Core Skills',
                'description': f'Your foundational skills have degraded by ~{degradation:.0f}%. Time to refresh!',
                'severity': 'high'
            })
        
        # Recommendation 3: Timeline
        recs.append({
            'priority': 3,
            'title': '⏱️ Estimated Upskilling Timeline',
            'description': f'To match current industry demands, expect 12-16 weeks of focused learning'
        })
        
        return recs
