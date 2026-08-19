from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone

from .models import JobApplication, Interview, AIAnalysis, Category, Tag


class JobTrackerTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password123', email='test@example.com')
        self.client = Client()
        self.client.login(username='testuser', password='password123')
        
        self.category = Category.objects.create(name='Software Engineering', slug='software-engineering')
        self.application = JobApplication.objects.create(
            user=self.user,
            job_title='Senior Python Developer',
            company_name='Tech Giant Inc.',
            category=self.category,
            location='San Francisco, CA',
            salary='$150,000 - $180,000',
            status=JobApplication.STATUS_APPLIED,
            job_description='We are looking for a Senior Python Developer skilled in Django, PostgreSQL, Docker, and REST APIs with 5+ years of experience.',
            notes='Referred by Alice.'
        )

    def test_dashboard_view(self):
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Senior Python Developer')

    def test_application_list_and_search(self):
        response = self.client.get(reverse('application_list') + '?q=Python')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Tech Giant Inc.')

        # Search no match
        response_empty = self.client.get(reverse('application_list') + '?q=NonExistentJobTitle123')
        self.assertNotContains(response_empty, 'Tech Giant Inc.')

    def test_application_create(self):
        response = self.client.post(reverse('application_create'), {
            'job_title': 'Frontend Engineer',
            'company_name': 'WebStudio',
            'category': self.category.id,
            'status': JobApplication.STATUS_WISHLIST,
            'location': 'Remote',
            'salary': '$120,000',
            'application_date': '2026-08-19',
            'job_description': 'React and TypeScript frontend engineer job description with 3 years experience.',
            'tags_input': 'Remote, React'
        })
        self.assertEqual(response.status_code, 302) # Redirects to detail view
        self.assertTrue(JobApplication.objects.filter(job_title='Frontend Engineer').exists())

    def test_interview_create(self):
        response = self.client.post(reverse('interview_create', args=[self.application.pk]), {
            'interview_type': Interview.TYPE_TECHNICAL,
            'interview_date': '2026-08-25T14:00',
            'meeting_link': 'https://zoom.us/j/123456789',
            'notes': 'Prepare algorithms and Django ORM concepts.'
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Interview.objects.filter(job_application=self.application).exists())
        
        # Check status updated to Interview
        self.application.refresh_from_db()
        self.assertEqual(self.application.status, JobApplication.STATUS_INTERVIEW)

    def test_ai_analysis_generation(self):
        response = self.client.get(reverse('ai_analysis', args=[self.application.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(AIAnalysis.objects.filter(job_application=self.application).exists())
        analysis = AIAnalysis.objects.get(job_application=self.application)
        self.assertIn('Python', analysis.important_technologies)
