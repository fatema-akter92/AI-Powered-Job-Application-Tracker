import os
import django
from django.utils import timezone
from datetime import timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ai_job_tracker.settings')
django.setup()

from django.contrib.auth.models import User
from tracker.models import Category, Tag, JobApplication, Interview, AIAnalysis
from tracker.ai_services import analyze_job_description

def seed():
    print("Seeding database...")
    
    # Demo User
    user, created = User.objects.get_or_create(username='demo', defaults={'email': 'demo@example.com'})
    if created:
        user.set_password('demo1234')
        user.save()
        print("Created demo user: username='demo', password='demo1234'")

    # Categories
    cat_se, _ = Category.objects.get_or_create(name='Software Engineering', slug='software-engineering')
    cat_data, _ = Category.objects.get_or_create(name='Data Science & AI', slug='data-science-ai')
    cat_pm, _ = Category.objects.get_or_create(name='Product Management', slug='product-management')
    cat_design, _ = Category.objects.get_or_create(name='UI/UX Design', slug='ui-ux-design')

    # Tags
    tag_remote, _ = Tag.objects.get_or_create(name='Remote', slug='remote')
    tag_ref, _ = Tag.objects.get_or_create(name='Referral', slug='referral')
    tag_high, _ = Tag.objects.get_or_create(name='High Priority', slug='high-priority')

    # Job Application 1
    job1, _ = JobApplication.objects.get_or_create(
        user=user,
        job_title='Senior Full-Stack Django Developer',
        company_name='Apex Software Systems',
        defaults={
            'category': cat_se,
            'location': 'San Francisco, CA (Hybrid)',
            'salary': '$140,000 - $165,000',
            'job_url': 'https://apexsoftware.example.com/careers/django-dev',
            'status': JobApplication.STATUS_INTERVIEW,
            'application_date': timezone.now().date() - timedelta(days=10),
            'job_description': (
                "Apex Software Systems is looking for a Senior Full-Stack Django Developer with 4+ years of experience. "
                "You will build high-performance web applications using Django, REST APIs, React, PostgreSQL, and Docker. "
                "Required skills include problem solving, system design, Agile methodologies, and CI/CD deployment pipelines."
            ),
            'notes': 'Spoke with recruiter Sarah on LinkedIn. Technical interview scheduled.'
        }
    )
    job1.tags.add(tag_remote, tag_high)

    # Job Application 2
    job2, _ = JobApplication.objects.get_or_create(
        user=user,
        job_title='AI / Machine Learning Engineer',
        company_name='Neural Cloud Solutions',
        defaults={
            'category': cat_data,
            'location': 'Remote',
            'salary': '$160,000 - $190,000',
            'job_url': 'https://neuralcloud.example.com/jobs/ml-engineer',
            'status': JobApplication.STATUS_SCREENING,
            'application_date': timezone.now().date() - timedelta(days=5),
            'job_description': (
                "Seeking an ML Engineer skilled in Python, PyTorch, LLMs, Vector Databases, and FastAPI. "
                "3+ years experience deploying AI models into production environments required."
            ),
            'notes': 'Submitted application via company portal.'
        }
    )
    job2.tags.add(tag_remote)

    # Job Application 3
    job3, _ = JobApplication.objects.get_or_create(
        user=user,
        job_title='Lead Frontend Engineer',
        company_name='DesignTech Solutions',
        defaults={
            'category': cat_se,
            'location': 'New York, NY',
            'salary': '$135,000 - $155,000',
            'job_url': 'https://designtech.example.com/careers',
            'status': JobApplication.STATUS_APPLIED,
            'application_date': timezone.now().date() - timedelta(days=2),
            'job_description': (
                "Join our frontend team working with React, TypeScript, Next.js, and CSS/Tailwind. "
                "Strong understanding of web performance optimization and component libraries needed."
            ),
            'notes': 'Follow up next week.'
        }
    )

    # Interviews
    Interview.objects.get_or_create(
        job_application=job1,
        interview_type=Interview.TYPE_TECHNICAL,
        defaults={
            'interview_date': timezone.now() + timedelta(days=3),
            'meeting_link': 'https://zoom.us/j/987654321',
            'notes': 'Technical live coding session focused on Django ORM, query optimization, and REST endpoints.'
        }
    )

    # AI Analyses
    for job in [job1, job2, job3]:
        if job.job_description:
            res = analyze_job_description(job.job_title, job.company_name, job.job_description)
            AIAnalysis.objects.update_or_create(
                job_application=job,
                defaults=res
            )

    print("Database seeding completed successfully!")

if __name__ == '__main__':
    seed()
