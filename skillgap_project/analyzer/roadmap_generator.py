"""
ROADMAP_GENERATOR.PY
====================
Generate personalized 30-60-90 day learning plans.

Purpose:
- Create week-by-week learning schedule
- Prioritize skills (mandatory first)
- Assign learning resources
- Calculate total time needed
- Provide milestones and checkpoints
"""

from datetime import datetime, timedelta
from .models import Skill, LearningResource


class RoadmapGenerator:
    """
    Generate week-by-week, day-by-day learning roadmap.
    
    Usage:
        generator = RoadmapGenerator(skill_gaps, time_frame_days=90)
        plan = generator.generate_90_day_plan()
    """
    
    def __init__(self, skill_gaps, time_frame_days=90):
        """
        Args:
            skill_gaps: List of skill objects or dicts with gap info
            time_frame_days: Total days available (default 90)
        """
        self.skill_gaps = skill_gaps
        self.time_frame_days = time_frame_days
        self.weeks = time_frame_days // 7
        self.start_date = datetime.now()
        self.end_date = self.start_date + timedelta(days=time_frame_days)
    
    def generate_90_day_plan(self):
        """
        Generate 30-60-90 day roadmap:
        - Days 1-30: Foundation (Mandatory skills, highest priority)
        - Days 31-60: Intermediate (Optional/lower priority skills)
        - Days 61-90: Advanced (Polish and prepare for interviews)
        
        Returns:
            dict: Complete 90-day learning roadmap
        """
        # Sort skills by priority
        mandatory_gaps = [g for g in self.skill_gaps if g.get('is_mandatory')]
        optional_gaps = [g for g in self.skill_gaps if not g.get('is_mandatory')]
        
        roadmap = {
            'total_days': self.time_frame_days,
            'start_date': self.start_date.strftime('%Y-%m-%d'),
            'end_date': self.end_date.strftime('%Y-%m-%d'),
            'phase_1_foundation': self._phase_1_foundation(mandatory_gaps),
            'phase_2_intermediate': self._phase_2_intermediate(optional_gaps),
            'phase_3_advanced': self._phase_3_advanced(),
            'total_hours_needed': self._calculate_total_hours(mandatory_gaps + optional_gaps),
            'success_tips': self._get_success_tips(),
            'weekly_schedule': self._generate_weekly_schedule(mandatory_gaps, optional_gaps)
        }
        
        return roadmap
    
    def _phase_1_foundation(self, mandatory_skills):
        """
        Days 1-30: Learn core, mandatory skills (3 hours/day).
        """
        phase_duration = 30  # days
        daily_hours = 3  # Recommended
        phase_start = self.start_date
        phase_end = phase_start + timedelta(days=30)
        
        plan = {
            'phase': 'Phase 1: Foundation',
            'duration': '30 days',
            'date_range': f"{phase_start.strftime('%Y-%m-%d')} to {phase_end.strftime('%Y-%m-%d')}",
            'description': 'Master mandatory skills required for the role',
            'daily_commitment': f'{daily_hours} hours/day',
            'weekly_hours': daily_hours * 7,
            'skills': [],
            'milestones': [],
            'total_hours_phase': 0
        }
        
        # Distribute mandatory skills across 30 days
        # Typically 4-6 skills can be learned in 30 days
        skills_per_week = 1.5  # ~1-2 skills per week
        
        for i, skill_gap in enumerate(mandatory_skills[:4]):  # Max 4 in foundation
            week_num = int(i / skills_per_week) + 1
            start_day = 1 + (i * 7)
            end_day = start_day + 6
            
            skill_obj = skill_gap.get('skill')
            resources = self._get_resources_for_skill(skill_obj)
            estimated_hours = self._estimate_hours(skill_obj, resources)
            
            plan['skills'].append({
                'position': i + 1,
                'week': week_num,
                'start_day': start_day,
                'end_day': min(end_day, 30),
                'skill_name': skill_obj.name if hasattr(skill_obj, 'name') else str(skill_obj),
                'skill_category': skill_obj.category if hasattr(skill_obj, 'category') else 'Unknown',
                'skill_difficulty': skill_obj.difficulty_level if hasattr(skill_obj, 'difficulty_level') else 'Intermediate',
                'resources': resources,
                'estimated_hours': estimated_hours,
                'daily_hours': estimated_hours / 7
            })
            
            plan['total_hours_phase'] += estimated_hours
            
            # Add milestone every 2 weeks
            if (i + 1) % 2 == 0:
                plan['milestones'].append({
                    'day': min(start_day + 7, 30),
                    'milestone': f'✅ Completed {i+1} foundation skills',
                    'achievement': 'Halfway through Phase 1!'
                })
        
        plan['milestones'].append({
            'day': 30,
            'milestone': f'🎉 Phase 1 Complete',
            'achievement': f"You've mastered {len(plan['skills'])} mandatory skills!"
        })
        
        return plan
    
    def _phase_2_intermediate(self, optional_skills):
        """
        Days 31-60: Learn intermediate/optional skills (2 hours/day).
        """
        phase_start = self.start_date + timedelta(days=30)
        phase_end = phase_start + timedelta(days=30)
        
        plan = {
            'phase': 'Phase 2: Intermediate',
            'duration': '30 days',
            'date_range': f"{phase_start.strftime('%Y-%m-%d')} to {phase_end.strftime('%Y-%m-%d')}",
            'description': 'Learn nice-to-have skills to boost your profile',
            'daily_commitment': '2 hours/day',
            'weekly_hours': 14,
            'skills': [],
            'milestones': [],
            'total_hours_phase': 0
        }
        
        # Include up to 6 optional skills
        for i, skill_gap in enumerate(optional_skills[:6]):
            week_num = int(i / 2) + 1
            
            skill_obj = skill_gap.get('skill')
            resources = self._get_resources_for_skill(skill_obj)
            estimated_hours = self._estimate_hours(skill_obj, resources, base_hours=15)
            
            plan['skills'].append({
                'position': i + 1,
                'week': week_num,
                'skill_name': skill_obj.name if hasattr(skill_obj, 'name') else str(skill_obj),
                'skill_category': skill_obj.category if hasattr(skill_obj, 'category') else 'Unknown',
                'resources': resources,
                'estimated_hours': estimated_hours
            })
            
            plan['total_hours_phase'] += estimated_hours
            
            if (i + 1) % 3 == 0:
                plan['milestones'].append({
                    'day': 30 + (i + 1) * 5,
                    'milestone': f'✅ Learned {i+1} bonus skills',
                    'achievement': 'Stand out with extra skills!'
                })
        
        plan['milestones'].append({
            'day': 60,
            'milestone': '🚀 Phase 2 Complete',
            'achievement': f"Now you have {len(plan['skills'])} bonus skills!"
        })
        
        return plan
    
    def _phase_3_advanced(self):
        """
        Days 61-90: Polish skills & prepare for placements (2 hours/day).
        """
        phase_start = self.start_date + timedelta(days=60)
        phase_end = self.end_date
        
        return {
            'phase': 'Phase 3: Advanced',
            'duration': '30 days',
            'date_range': f"{phase_start.strftime('%Y-%m-%d')} to {phase_end.strftime('%Y-%m-%d')}",
            'description': 'Polish skills and prepare for placement interviews',
            'daily_commitment': '2 hours/day',
            'weekly_hours': 14,
            'activities': [
                {
                    'week': 1,
                    'activity': 'Build Mini Portfolio Projects',
                    'description': 'Create 1-2 small projects showcasing learned skills',
                    'hours': 10
                },
                {
                    'week': 2,
                    'activity': 'Practice Coding Challenges',
                    'description': 'Solve problems on LeetCode, HackerRank',
                    'hours': 12
                },
                {
                    'week': 3,
                    'activity': 'Mock Interviews',
                    'description': 'Practice technical and HR interviews',
                    'hours': 10
                },
                {
                    'week': 4,
                    'activity': 'Resume & LinkedIn Optimization',
                    'description': 'Showcase your new skills professionally',
                    'hours': 6
                }
            ],
            'milestones': [
                {
                    'day': 70,
                    'milestone': '💼 Build Your Portfolio',
                    'task': 'Create 1-2 projects on GitHub'
                },
                {
                    'day': 80,
                    'milestone': '📝 Practice Interviews',
                    'task': 'Complete 5+ mock interviews'
                },
                {
                    'day': 90,
                    'milestone': '🎯 Ready for Placement!',
                    'achievement': 'You\'re now prepared to apply!'
                }
            ],
            'total_hours_phase': 38
        }
    
    def _generate_weekly_schedule(self, mandatory_gaps, optional_gaps):
        """Generate week-by-week breakdown."""
        schedule = []
        
        weeks_for_mandatory = max(4, len(mandatory_gaps))
        weeks_for_optional = max(4, len(optional_gaps))
        
        for week in range(1, self.weeks + 1):
            week_start = self.start_date + timedelta(days=(week - 1) * 7)
            week_end = week_start + timedelta(days=6)
            
            if week <= 4:  # Phase 1
                skills_in_week = mandatory_gaps[
                    int((week - 1) * len(mandatory_gaps) / 4 ):
                    int(week * len(mandatory_gaps) / 4)
                ]
                phase = 'Phase 1: Foundation'
            elif week <= 8:  # Phase 2
                idx = week - 5
                skills_in_week = optional_gaps[
                    int((idx - 1) * len(optional_gaps) / 4):
                    int((idx) * len(optional_gaps) / 4)
                ]
                phase = 'Phase 2: Intermediate'
            else:  # Phase 3
                phase = 'Phase 3: Advanced'
                skills_in_week = []
            
            schedule.append({
                'week': week,
                'phase': phase,
                'start_date': week_start.strftime('%Y-%m-%d'),
                'end_date': week_end.strftime('%Y-%m-%d'),
                'daily_hours': 3 if week <= 4 else 2,
                'total_hours': 21 if week <= 4 else 14,
                'skills_to_focus': [s.get('skill').name if hasattr(s.get('skill'), 'name') else str(s) for s in skills_in_week]
            })
        
        return schedule
    
    def _calculate_total_hours(self, skill_gaps):
        """Calculate total hours needed for all skills."""
        total = 0
        for gap in skill_gaps:
            skill_obj = gap.get('skill')
            resources = self._get_resources_for_skill(skill_obj)
            total += self._estimate_hours(skill_obj, resources)
        return total
    
    def _get_resources_for_skill(self, skill, limit=3):
        """Fetch recommended learning resources for skill."""
        try:
            if not skill:
                return []
            
            # Prioritize free resources first
            resources = LearningResource.objects.filter(
                skill=skill,
                is_free=True
            ).order_by('-estimated_hours')[:limit]
            
            # If not enough, add paid resources
            if len(resources) < limit:
                paid = LearningResource.objects.filter(
                    skill=skill,
                    is_free=False
                ).order_by('-estimated_hours')[:limit - len(resources)]
                resources = list(resources) + list(paid)
            
            return [
                {
                    'title': r.title,
                    'type': r.resource_type,
                    'url': r.url,
                    'hours': r.estimated_hours,
                    'difficulty': r.difficulty_level,
                    'free': r.is_free
                }
                for r in resources[:limit]
            ]
        except:
            return []
    
    def _estimate_hours(self, skill, resources, base_hours=20):
        """
        Estimate hours needed to learn a skill.
        
        Base calculation:
        - Beginner: 20 hours
        - Intermediate: 30 hours  
        - Advanced: 40+ hours
        """
        difficulty_map = {
            'Beginner': 20,
            'Intermediate': 30,
            'Advanced': 40
        }
        
        if hasattr(skill, 'difficulty_level'):
            base = difficulty_map.get(skill.difficulty_level, base_hours)
        else:
            base = base_hours
        
        # Adjust based on available resources
        if resources:
            total_resource_hours = sum(r.get('hours', 10) for r in resources)
            return min(total_resource_hours, base * 1.5)  # Don't exceed 1.5x base
        
        return base
    
    def _get_success_tips(self):
        """Return tips for staying on track."""
        return [
            '⏰ Follow the daily schedule consistently - consistency beats intensity',
            '📚 Mix theory with hands-on practice - learn by doing',
            '🔗 Build projects while learning - create portfolio',
            '❓ Join online communities for support - Stack Overflow, Reddit',
            '📊 Track your progress weekly - celebrate small wins',
            '💪 Review weekly to retain concepts - spaced repetition works',
            '🎯 Join study groups - teaching others solidifies knowledge',
            '⚡ Stay motivated - remember why you started'
        ]
