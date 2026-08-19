from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def __str__(self):
        return self.name


class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(max_length=50, unique=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class JobApplication(models.Model):
    STATUS_WISHLIST = 'Wishlist'
    STATUS_APPLIED = 'Applied'
    STATUS_SCREENING = 'Screening'
    STATUS_INTERVIEW = 'Interview'
    STATUS_SELECTED = 'Selected'
    STATUS_REJECTED = 'Rejected'

    STATUS_CHOICES = [
        (STATUS_WISHLIST, 'Wishlist'),
        (STATUS_APPLIED, 'Applied'),
        (STATUS_SCREENING, 'Screening'),
        (STATUS_INTERVIEW, 'Interview'),
        (STATUS_SELECTED, 'Selected'),
        (STATUS_REJECTED, 'Rejected'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='job_applications')
    job_title = models.CharField(max_length=255)
    company_name = models.CharField(max_length=255)
    job_description = models.TextField(blank=True, default='')
    location = models.CharField(max_length=255, blank=True, default='')
    salary = models.CharField(max_length=100, blank=True, default='')
    job_url = models.URLField(blank=True, default='')
    application_date = models.DateField(default=timezone.now)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_APPLIED)
    notes = models.TextField(blank=True, default='')
    
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='job_applications')
    tags = models.ManyToManyField(Tag, blank=True, related_name='job_applications')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at', '-application_date']

    def __str__(self):
        return f"{self.job_title} at {self.company_name}"

    @property
    def status_badge_class(self):
        mapping = {
            self.STATUS_WISHLIST: 'bg-secondary',
            self.STATUS_APPLIED: 'bg-primary',
            self.STATUS_SCREENING: 'bg-info text-dark',
            self.STATUS_INTERVIEW: 'bg-warning text-dark',
            self.STATUS_SELECTED: 'bg-success',
            self.STATUS_REJECTED: 'bg-danger',
        }
        return mapping.get(self.status, 'bg-secondary')


class Interview(models.Model):
    TYPE_BEHAVIORAL = 'Behavioral'
    TYPE_TECHNICAL = 'Technical'
    TYPE_HR = 'HR Screening'
    TYPE_SYSTEM_DESIGN = 'System Design'
    TYPE_FINAL = 'Final Round'
    TYPE_OTHER = 'Other'

    TYPE_CHOICES = [
        (TYPE_BEHAVIORAL, 'Behavioral'),
        (TYPE_TECHNICAL, 'Technical'),
        (TYPE_HR, 'HR Screening'),
        (TYPE_SYSTEM_DESIGN, 'System Design'),
        (TYPE_FINAL, 'Final Round'),
        (TYPE_OTHER, 'Other'),
    ]

    job_application = models.ForeignKey(JobApplication, on_delete=models.CASCADE, related_name='interviews')
    interview_date = models.DateTimeField()
    interview_type = models.CharField(max_length=50, choices=TYPE_CHOICES, default=TYPE_TECHNICAL)
    meeting_link = models.URLField(blank=True, default='')
    notes = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['interview_date']

    def __str__(self):
        return f"{self.interview_type} Interview for {self.job_application.job_title}"


class AIAnalysis(models.Model):
    job_application = models.OneToOneField(JobApplication, on_delete=models.CASCADE, related_name='ai_analysis')
    job_summary = models.TextField()
    required_skills = models.TextField()
    required_experience = models.TextField()
    important_technologies = models.TextField()
    interview_suggestions = models.TextField()
    match_score = models.IntegerField(default=85)
    generated_questions = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"AI Analysis for {self.job_application.job_title}"
