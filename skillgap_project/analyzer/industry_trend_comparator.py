"""
INDUSTRY_TREND_COMPARATOR.PY
=============================
Compare student's graduation year trends vs current industry trends.

Purpose:
- Identify skills that are still relevant
- Find emerging skills to learn
- Track declining/obsolete skills
- Understand industry evolution
"""

from django.db.models import Avg
from .models import IndustryTrend, StudentSkill, Skill


class IndustryTrendComparator:
    """
    Compare skills known at graduation vs skills needed today.
    
    Usage:
        comparator = IndustryTrendComparator(student_profile, job_role=optional)
        relevance = comparator.compare_skill_relevance()
        emerging = comparator.find_emerging_skills_to_learn()
    """
    
    def __init__(self, student_profile, job_role=None):
        self.student = student_profile
        self.job_role = job_role
        self.grad_year = student_profile.graduation_year
        self.current_year = __import__('datetime').datetime.now().year
    
    def compare_skill_relevance(self):
        """
        For each skill student has:
        - Was it demanded in graduation year?
        - Is it still demanded today?
        - Has demand changed?
        
        Returns: dict with relevance analysis
        """
        student_skills = StudentSkill.objects.filter(
            student=self.student
        ).select_related('skill')
        
        relevance_analysis = {
            'still_relevant': [],  # High then, High now
            'increasingly_relevant': [],  # Low then, High now
            'declining_relevance': [],  # High then, Low now
            'no_longer_relevant': [],  # Low then, Low now
            'new_skill': []  # Didn't exist when graduated
        }
        
        for student_skill in student_skills:
            skill = student_skill.skill
            
            # Get trends for graduation year and current year
            grad_trend = IndustryTrend.objects.filter(
                skill=skill,
                year=self.grad_year
            ).first()
            
            current_trend = IndustryTrend.objects.filter(
                skill=skill,
                year__gte=self.current_year
            ).order_by('-year').first()
            
            grad_demand = grad_trend.demand_percentage if grad_trend else 0
            current_demand = current_trend.demand_percentage if current_trend else 0
            
            trend_color = self._get_trend_color(grad_demand, current_demand)
            
            # Categorize
            if current_demand > 50:
                if grad_demand > 50:
                    relevance_analysis['still_relevant'].append({
                        'skill': skill,
                        'grad_demand': grad_demand,
                        'current_demand': current_demand,
                        'change': current_demand - grad_demand,
                        'status': '✓ STILL RELEVANT',
                        'color': trend_color,
                        'student_proficiency': student_skill.proficiency_level
                    })
                else:
                    relevance_analysis['increasingly_relevant'].append({
                        'skill': skill,
                        'grad_demand': grad_demand,
                        'current_demand': current_demand,
                        'change': current_demand - grad_demand,
                        'status': '📈 INCREASINGLY RELEVANT',
                        'color': trend_color,
                        'student_proficiency': student_skill.proficiency_level
                    })
            else:
                if grad_demand > 50:
                    relevance_analysis['declining_relevance'].append({
                        'skill': skill,
                        'grad_demand': grad_demand,
                        'current_demand': current_demand,
                        'change': current_demand - grad_demand,
                        'status': '📉 DECLINING',
                        'color': trend_color,
                        'student_proficiency': student_skill.proficiency_level
                    })
                else:
                    if grad_demand == 0 and current_demand == 0:
                        relevance_analysis['new_skill'].append({
                            'skill': skill,
                            'grad_demand': grad_demand,
                            'current_demand': current_demand,
                            'status': '🆕 NEW SKILL',
                            'color': '#FF6600'
                        })
                    else:
                        relevance_analysis['no_longer_relevant'].append({
                            'skill': skill,
                            'grad_demand': grad_demand,
                            'current_demand': current_demand,
                            'change': current_demand - grad_demand,
                            'status': '❌ OBSOLETE',
                            'color': '#CC0000'
                        })
        
        return relevance_analysis
    
    def find_emerging_skills_to_learn(self, limit=10):
        """
        Find high-demand skills that:
        1. Didn't exist/had low demand in graduation year
        2. Are high demand now
        3. Align with student's interests
        
        Returns:
            list: Emerging skills sorted by demand growth
        """
        try:
            current_trends = IndustryTrend.objects.filter(
                year__gte=self.current_year,
                demand_percentage__gte=70,
                trend_type='EMERGING'
            ).select_related('skill')
            
            student_skills = StudentSkill.objects.filter(
                student=self.student
            ).values_list('skill_id', flat=True)
            
            emerging = []
            for trend in current_trends:
                # Skip if student already has this skill
                if trend.skill.id in student_skills:
                    continue
                
                # Get grad year trend for comparison
                grad_trend = IndustryTrend.objects.filter(
                    skill=trend.skill,
                    year=self.grad_year
                ).first()
                
                growth = trend.demand_percentage - (grad_trend.demand_percentage if grad_trend else 0)
                
                emerging.append({
                    'skill': trend.skill,
                    'skill_id': trend.skill.id,
                    'skill_name': trend.skill.name,
                    'current_demand': trend.demand_percentage,
                    'grad_demand': grad_trend.demand_percentage if grad_trend else 0,
                    'demand_growth': growth,
                    'average_salary': trend.average_salary,
                    'difficulty': trend.skill.difficulty_level,
                    'category': trend.skill.category
                })
            
            # Sort by demand growth (highest first)
            emerging = sorted(emerging, key=lambda x: x['demand_growth'], reverse=True)
            
            return emerging[:limit]
        
        except Exception as e:
            return []
    
    def get_skill_trajectory(self, skill):
        """
        Get historical demand trajectory for a skill.
        
        Returns:
            list: Year-by-year demand data
        """
        trends = IndustryTrend.objects.filter(
            skill=skill
        ).order_by('year')
        
        trajectory = [
            {
                'year': t.year,
                'demand': t.demand_percentage,
                'trend_type': t.trend_type,
                'salary': t.average_salary
            }
            for t in trends
        ]
        
        return trajectory
    
    def get_industry_summary(self):
        """
        Get overall industry trend summary.
        
        Returns:
            dict: Summary statistics about current industry
        """
        current_trends = IndustryTrend.objects.filter(year__gte=self.current_year)
        
        emerging_count = current_trends.filter(trend_type='EMERGING').count()
        declining_count = current_trends.filter(trend_type='DECLINING').count()
        stable_count = current_trends.filter(trend_type='STABLE').count()
        
        avg_demand = current_trends.aggregate(Avg('demand_percentage'))['demand_percentage__avg'] or 0
        
        # Top skills by demand
        top_skills = current_trends.order_by('-demand_percentage')[:5]
        
        return {
            'year': self.current_year,
            'total_skills_tracked': current_trends.count(),
            'emerging_skills_count': emerging_count,
            'declining_skills_count': declining_count,
            'stable_skills_count': stable_count,
            'average_demand': round(avg_demand, 2),
            'top_skills': [
                {
                    'skill': t.skill.name,
                    'demand': t.demand_percentage,
                    'salary': t.average_salary,
                    'category': t.skill.category
                }
                for t in top_skills
            ]
        }
    
    def _get_trend_color(self, grad_demand, current_demand):
        """Get color code for trend visualization."""
        change = current_demand - grad_demand
        
        if change > 20:
            return '#00CC00'  # Strong growth - green
        elif change > 0:
            return '#99CC00'  # Slight growth - light green
        elif change > -20:
            return '#FF9900'  # Slight decline - orange
        else:
            return '#CC0000'  # Strong decline - red
