from django.core.management.base import BaseCommand

from analyzer.models import Company, JobRole, JobRoleSkill, Skill


class Command(BaseCommand):
    help = 'Seed example companies, roles and required skills into the database'

    def handle(self, *args, **options):
        seed_data = [
            {
                'company': {'name': 'Tata Consultancy Services', 'code': 'TCS', 'description': 'TCS - IT services and consulting', 'website': 'https://www.tcs.com', 'headquarters': 'Mumbai, India', 'established_year': 1968},
                'roles': [
                    {'title': 'Junior Python Developer', 'required_skills': ['Python', 'Django', 'Git'], 'salary_range': '3-5 LPA', 'required_experience': 0},
                    {'title': 'Frontend Developer', 'required_skills': ['HTML', 'CSS', 'JavaScript', 'React'], 'salary_range': '3-5 LPA', 'required_experience': 0},
                ]
            },
            {
                'company': {'name': 'Infosys Limited', 'code': 'INFY', 'description': 'Infosys - Global consulting and IT company', 'website': 'https://www.infosys.com', 'headquarters': 'Bengaluru, India', 'established_year': 1981},
                'roles': [
                    {'title': 'Data Analyst', 'required_skills': ['SQL', 'Python', 'Excel'], 'salary_range': '3-6 LPA', 'required_experience': 0},
                    {'title': 'Java Developer', 'required_skills': ['Java', 'Spring', 'Git'], 'salary_range': '3-5 LPA', 'required_experience': 0},
                ]
            },
            {
                'company': {'name': 'Accenture', 'code': 'ACN', 'description': 'Accenture - Global professional services', 'website': 'https://www.accenture.com', 'headquarters': 'Dublin, Ireland', 'established_year': 1989},
                'roles': [
                    {'title': 'Cloud Engineer', 'required_skills': ['AWS', 'Docker', 'Linux'], 'salary_range': '4-8 LPA', 'required_experience': 1},
                    {'title': 'Machine Learning Engineer', 'required_skills': ['Python', 'Machine Learning', 'TensorFlow'], 'salary_range': '5-10 LPA', 'required_experience': 1},
                ]
            }
        ]

        created = 0
        for entry in seed_data:
            cdata = entry['company']
            company, _ = Company.objects.get_or_create(
                code=cdata['code'],
                defaults={
                    'name': cdata['name'],
                    'description': cdata['description'],
                    'website': cdata['website'],
                    'headquarters': cdata['headquarters'],
                    'established_year': cdata['established_year']
                }
            )

            for role_data in entry['roles']:
                role, created_role = JobRole.objects.get_or_create(
                    company=company,
                    title=role_data['title'],
                    defaults={
                        'description': role_data.get('description', ''),
                        'required_experience': role_data.get('required_experience', 0),
                        'salary_range': role_data.get('salary_range', '')
                    }
                )

                # Ensure skills exist and link them
                for skill_name in role_data['required_skills']:
                    skill, _ = Skill.objects.get_or_create(
                        name=skill_name,
                        defaults={'category': 'Other', 'description': f'{skill_name} skill'}
                    )

                    JobRoleSkill.objects.get_or_create(
                        job_role=role,
                        skill=skill,
                        defaults={'proficiency_level': 'Basic', 'is_mandatory': True}
                    )

                if created_role:
                    created += 1

        self.stdout.write(self.style.SUCCESS(f'Seeding complete. {created} new roles created (companies and skills created if missing).'))
