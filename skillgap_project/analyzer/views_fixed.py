from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .skills_analyzer import SkillGapAnalyzer

@login_required(login_url='analyzer:login')
def manual_skill_gap(request):
    """
    NEW: Manual skill gap analysis using exact template inputs.
    Matches task specification perfectly.
    """
    if request.method == 'POST':
        try:
            grad_year = int(request.POST['graduation_year'])
            curr_year = int(request.POST['current_year'])
            curr_skills = request.POST['current_skills'].strip()
            college_skills = request.POST['college_skills'].strip()
            target_role = request.POST['target_role'].strip()
            
            result = SkillGapAnalyzer.analyze_template_inputs(
                grad_year, curr_year, curr_skills, college_skills, target_role
            )
            
            return render(request, 'analyzer/manual_skill_gap.html', {'result': result})
        except ValueError as e:
            messages.error(request, 'Please enter valid numbers for years.')
        except Exception as e:
            messages.error(request, f'Analysis failed: {str(e)}')
    
    return render(request, 'analyzer/manual_skill_gap.html')
