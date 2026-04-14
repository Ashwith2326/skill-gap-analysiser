"""
PLACEMENT_PREDICTOR.PY
======================
Predict placement probability using multiple factors.

Purpose:
- Calculate placement probability (0-100%)
- Use weighted formula combining multiple factors
- Categorize risk level
- Provide actionable recommendations
"""

from datetime import datetime, timedelta
from django.db.models import Count
from .models import StudentSkill


class PlacementPredictor:
    """
    Predict placement probability based on:
    1. Skill match % (50% weight)
    2. CGPA/Academics (20% weight)
    3. Career Readiness/Years Gap (15% weight)
    4. Learning Activity (10% weight)
    5. Soft Skills (5% weight)
    
    Usage:
        predictor = PlacementPredictor(student_profile, analysis_result)
        probability = predictor.calculate_placement_probability()
    """
    
    def __init__(self, student_profile, analysis_result=None):
        """
        Args:
            student_profile: StudentProfile instance
            analysis_result: Result dict from SkillGapAnalyzer.analyze() (optional)
        """
        self.student = student_profile
        self.analysis = analysis_result or {}
        self.current_year = datetime.now().year
    
    def calculate_placement_probability(self):
        """
        Calculate placement probability (0-100%).
        
        Weighted factors:
        - Skill Match: 50%
        - CGPA & Academics: 20%
        - Career Readiness: 15%
        - Learning Activity: 10%
        - Soft Skills: 5%
        
        Returns:
            dict: Comprehensive placement probability report
        """
        
        # Factor 1: Skill Match (50%)
        skill_match_score = self.analysis.get('placement_readiness', 0)
        skill_factor = (skill_match_score / 100) * 50
        
        # Factor 2: CGPA/Academics (20%)
        cgpa_factor = self._calculate_cgpa_factor()
        
        # Factor 3: Career Readiness (15%)
        readiness_factor = self._calculate_readiness_factor()
        
        # Factor 4: Learning Activity (10%)
        learning_factor = self._calculate_learning_factor()
        
        # Factor 5: Soft Skills (5%)
        soft_skill_factor = self._calculate_soft_skills_factor()
        
        # Total Score
        total_score = (
            skill_factor + cgpa_factor + readiness_factor + 
            learning_factor + soft_skill_factor
        )
        
        # Cap at 100
        total_score = min(total_score, 100)
        
        risk_category = self._categorize_risk(total_score)
        
        return {
            'placement_probability': round(total_score, 2),
            'probability_percentage': round(total_score, 0),
            'risk_category': risk_category['category'],
            'risk_emoji': risk_category['emoji'],
            'risk_color': risk_category['color'],
            'risk_message': risk_category['message'],
            
            # Factor breakdown (for understanding)
            'factors_breakdown': {
                'skill_match': {
                    'score': round(skill_factor, 2),
                    'weight': 50,
                    'percentage': round(skill_match_score, 2)
                },
                'academic_score': {
                    'score': round(cgpa_factor, 2),
                    'weight': 20,
                    'cgpa': self.student.cgpa
                },
                'career_readiness': {
                    'score': round(readiness_factor, 2),
                    'weight': 15,
                    'years_gap': self.current_year - self.student.graduation_year
                },
                'learning_activity': {
                    'score': round(learning_factor, 2),
                    'weight': 10,
                    'recent_skills_added': self._count_recent_skills()
                },
                'soft_skills': {
                    'score': round(soft_skill_factor, 2),
                    'weight': 5,
                    'soft_skills_count': self._count_soft_skills()
                }
            },
            
            # Recommendations
            'recommendations': self._get_recommendations(total_score),
            
            # Timeline to placement
            'timeline_to_placement': self._estimate_timeline(total_score),
            
            # Confidence level
            'confidence_level': self._get_confidence_level(total_score)
        }
    
    def _calculate_cgpa_factor(self):
        """Calculate CGPA contribution (20%)."""
        cgpa = self.student.cgpa
        
        # Convert CGPA (0-10) to percentage (0-100)
        cgpa_percentage = (cgpa / 10) * 100
        
        # Apply to 20% weight
        factor = (cgpa_percentage / 100) * 20
        
        # Bonus for high CGPA (8+)
        if cgpa >= 8.0:
            factor += 1  # Bonus point
        
        return min(factor, 20)  # Cap at 20
    
    def _calculate_readiness_factor(self):
        """Calculate career readiness contribution (15%)."""
        years_gap = self.current_year - self.student.graduation_year
        
        if years_gap <= 0.5:
            readiness_score = 95  # Fresh grad, highly employable
        elif years_gap <= 1:
            readiness_score = 85  # ~1 year, still fresh
        elif years_gap <= 2:
            readiness_score = 70  # 2 years, moderate gap
        elif years_gap <= 3:
            readiness_score = 55  # 3 years, significant gap
        else:
            readiness_score = 40  # 3+ years, major gap
        
        # Apply to 15% weight
        factor = (readiness_score / 100) * 15
        
        return min(factor, 15)
    
    def _calculate_learning_factor(self):
        """Calculate learning activity contribution (10%)."""
        # Count skills added in last 30 days
        recent_skills = self._count_recent_skills()
        
        # Each recent skill = 3 points (max 10 points)
        learning_factor = min(recent_skills * 3, 10)
        
        return learning_factor
    
    def _calculate_soft_skills_factor(self):
        """Calculate soft skills contribution (5%)."""
        soft_skills_count = self._count_soft_skills()
        
        # Each soft skill = 1 point (max 5 points)
        soft_skill_factor = min(soft_skills_count * 1, 5)
        
        return soft_skill_factor
    
    def _count_recent_skills(self):
        """Count skills added in last 30 days."""
        cutoff_date = datetime.now() - timedelta(days=30)
        
        recent = StudentSkill.objects.filter(
            student=self.student,
            added_on__gte=cutoff_date
        ).count()
        
        return recent
    
    def _count_soft_skills(self):
        """Count soft skills student has."""
        soft_skills = StudentSkill.objects.filter(
            student=self.student,
            skill__category='SoftSkills'
        ).count()
        
        return soft_skills
    
    def _categorize_risk(self, score):
        """Categorize placement probability."""
        if score >= 85:
            return {
                'category': '🎉 HIGHLY LIKELY',
                'emoji': '🎉',
                'color': '#00CC00',
                'message': 'Excellent! You have very good chances of placement'
            }
        elif score >= 70:
            return {
                'category': '👍 LIKELY',
                'emoji': '👍',
                'color': '#99CC00',
                'message': 'Good! You\'re well-prepared for placements'
            }
        elif score >= 50:
            return {
                'category': '⚠️ POSSIBLE',
                'emoji': '⚠️',
                'color': '#FF9900',
                'message': 'Fair chance - some additional preparation needed'
            }
        elif score >= 30:
            return {
                'category': '❌ UNLIKELY',
                'emoji': '❌',
                'color': '#FF6600',
                'message': 'Low chances - significant upskilling required'
            }
        else:
            return {
                'category': '🔴 CRITICAL',
                'emoji': '🔴',
                'color': '#CC0000',
                'message': 'Very low chances - urgent intervention needed'
            }
    
    def _get_recommendations(self, score):
        """Generate recommendations based on probability."""
        recs = []
        
        if score < 30:
            recs.append({
                'priority': 'URGENT',
                'icon': '🔴',
                'action': 'Focus on learning 5-10 core mandatory skills',
                'rationale': f'Your current score ({score:.0f}%) is below acceptable threshold'
            })
            recs.append({
                'priority': 'HIGH',
                'icon': '⚡',
                'action': 'Target entry-level roles first',
                'rationale': 'Build experience with simpler positions'
            })
        elif score < 50:
            recs.append({
                'priority': 'HIGH',
                'icon': '⚠️',
                'action': 'Complete learning roadmap for mandatory skills',
                'rationale': f'Reach {{score:.0f}}% by focusing on essentials'
            })
            recs.append({
                'priority': 'MEDIUM',
                'icon': '📈',
                'action': 'Build 1-2 targeted projects',
                'rationale': 'Practical projects significantly boost chances'
            })
        elif score < 70:
            recs.append({
                'priority': 'MEDIUM',
                'icon': '📚',
                'action': 'Learn 3-4 bonus skills from your roadmap',
                'rationale': 'Push from {score:.0f}% to 70%+ with targeted learning'
            })
            recs.append({
                'priority': 'MEDIUM',
                'icon': '💼',
                'action': 'Build portfolio projects',
                'rationale': 'Demonstrate practical skills to employers'
            })
        elif score < 85:
            recs.append({
                'priority': 'LOW',
                'icon': '🎯',
                'action': 'Start applying to relevant job positions',
                'rationale': f'Your {score:.0f}% placement probability is good - go apply!'
            })
            recs.append({
                'priority': 'LOW',
                'icon': '🧠',
                'action': 'Practice interview questions and mock interviews',
                'rationale': 'Polish soft skills for final round'
            })
        else:
            recs.append({
                'priority': 'INFO',
                'icon': '✅',
                'action': 'You\'re very well prepared! Start aggressive job search',
                'rationale': f'Excellent {score:.0f}% score - expect offers soon'
            })
            recs.append({
                'priority': 'INFO',
                'icon': '🏆',
                'action': 'Help others prepare - pay it forward',
                'rationale': 'Give back to the community'
            })
        
        return recs
    
    def _estimate_timeline(self, score):
        """Estimate timeline to achieve placement readiness (80%+)."""
        gap = 80 - score
        
        if gap <= 0:
            return {
                'status': 'READY NOW',
                'message': 'You\'re already at placement-ready level!',
                'weeks_needed': 0
            }
        
        # Rough estimate: can improve 10-15 points per week with focused learning
        weeks_needed = max(1, int(gap / 12))
        
        if weeks_needed <= 2:
            timeline_msg = f'About {weeks_needed} weeks of focused learning'
        elif weeks_needed <= 4:
            timeline_msg = f'{weeks_needed}-{weeks_needed+1} weeks (1 month)'
        elif weeks_needed <= 8:
            timeline_msg = f'{int(weeks_needed/2)} months'
        else:
            timeline_msg = f'{int(weeks_needed/4)}+ months'
        
        target_date = datetime.now() + timedelta(weeks=weeks_needed)
        
        return {
            'status': f'READY IN {weeks_needed} WEEKS',
            'message': timeline_msg,
            'weeks_needed': weeks_needed,
            'target_date': target_date.strftime('%Y-%m-%d'),
            'daily_commitment': '2-3 hours/day for focused learning'
        }
    
    def _get_confidence_level(self, score):
        """Get confidence level in prediction."""
        # Confidence depends on:
        # 1. Factors completeness (do we have all info?)
        # 2. Score consistency (high/low scores are more predictive)
        
        # Simple model: edges are more confident
        if score <= 20 or score >= 80:
            confidence = 'HIGH'
        elif score <= 35 or score >= 65:
            confidence = 'MEDIUM-HIGH'
        else:
            confidence = 'MEDIUM'
        
        return {
            'level': confidence,
            'explanation': 'Based on skill match, academics, and learning activity'
        }
    
    def predict(self):
        """
        Public method to predict placement probability for a student.
        Works with just the student profile (doesn't require analysis_result).
        
        Returns:
            dict: Prediction result with probability and recommendations
        """
        # Get average skill match from student's recent analyses
        from .models import SkillGapAnalysis
        recent_analyses = SkillGapAnalysis.objects.filter(
            student=self.student
        ).order_by('-analyzed_on')[:5]
        
        if recent_analyses.exists():
            avg_readiness = sum(a.placement_readiness_percentage for a in recent_analyses) / len(recent_analyses)
            self.analysis = {'placement_readiness': avg_readiness}
        else:
            # No analyses, use student skill count as proxy
            skill_count = StudentSkill.objects.filter(student=self.student).count()
            self.analysis = {'placement_readiness': min(skill_count * 10, 50)}
        
        # Calculate probability
        skill_match_score = self.analysis.get('placement_readiness', 0)
        skill_factor = (skill_match_score / 100) * 50
        
        cgpa_factor = self._calculate_cgpa_factor()
        readiness_factor = self._calculate_readiness_factor()
        learning_factor = self._calculate_learning_factor()
        soft_skill_factor = self._calculate_soft_skills_factor()
        
        total_score = (
            skill_factor + cgpa_factor + readiness_factor + 
            learning_factor + soft_skill_factor
        )
        total_score = min(total_score, 100)
        
        risk_category = self._categorize_risk(total_score)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(total_score)
        
        return {
            'probability': round(total_score, 2),
            'category': risk_category['category'],
            'emoji': risk_category['emoji'],
            'message': risk_category['message'],
            'factors': {
                'skill_match': round(skill_factor, 2),
                'academics': round(cgpa_factor, 2),
                'readiness': round(readiness_factor, 2),
                'learning': round(learning_factor, 2),
                'soft_skills': round(soft_skill_factor, 2)
            },
            'recommendations': recommendations
        }
    
    def _generate_recommendations(self, score):
        """Generate actionable recommendations based on prediction score."""
        recommendations = []
        
        if score < 40:
            recommendations.append({
                'title': 'Increase Skill Count',
                'description': 'Work on developing more technical skills needed by companies'
            })
            recommendations.append({
                'title': 'Start Study Plans',
                'description': 'Create and complete 30-day study plans for key skills'
            })
            recommendations.append({
                'title': 'Improve CGPA',
                'description': 'A higher CGPA (>7.0) significantly improves placement chances'
            })
        
        elif score < 70:
            recommendations.append({
                'title': 'Upskill Further',
                'description': 'Focus on skills with high industry demand'
            })
            recommendations.append({
                'title': 'Complete More Analyses',
                'description': 'Analyze more job roles to understand market requirements'
            })
            recommendations.append({
                'title': 'Develop Soft Skills',
                'description': 'Communication and teamwork are valued by employers'
            })
        
        else:
            recommendations.append({
                'title': 'Maintain Momentum',
                'description': 'Keep learning and improving your skills'
            })
            recommendations.append({
                'title': 'Practice Interview',
                'description': 'Prepare for technical and HR interviews'
            })
            recommendations.append({
                'title': 'Build Portfolio',
                'description': 'Showcase your projects on GitHub and personal website'
            })
        
        return recommendations
