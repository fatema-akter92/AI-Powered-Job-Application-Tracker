from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count
from django.utils import timezone

from .models import JobApplication, Interview, AIAnalysis, Category, Tag
from .forms import UserRegistrationForm, JobApplicationForm, InterviewForm
from .ai_services import analyze_job_description


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome to AI Job Tracker, {user.username}! Your account has been created.")
            return redirect('dashboard')
        else:
            messages.error(request, "Registration failed. Please correct the errors below.")
    else:
        form = UserRegistrationForm()
    return render(request, 'tracker/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
        
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            next_url = request.GET.get('next', 'dashboard')
            return redirect(next_url)
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'tracker/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('login')


@login_required
def dashboard_view(request):
    user_apps = JobApplication.objects.filter(user=request.user)
    total_apps = user_apps.count()

    # Status counts breakdown
    status_counts_raw = user_apps.values('status').annotate(count=Count('status'))
    status_dict = {item['status']: item['count'] for item in status_counts_raw}
    
    statuses_data = []
    for code, label in JobApplication.STATUS_CHOICES:
        count = status_dict.get(code, 0)
        percentage = round((count / total_apps * 100), 1) if total_apps > 0 else 0
        statuses_data.append({
            'code': code,
            'label': label,
            'count': count,
            'percentage': percentage
        })

    recent_applications = user_apps[:5]

    upcoming_interviews = Interview.objects.filter(
        job_application__user=request.user,
        interview_date__gte=timezone.now()
    ).select_related('job_application').order_by('interview_date')[:5]

    context = {
        'total_apps': total_apps,
        'statuses_data': statuses_data,
        'recent_applications': recent_applications,
        'upcoming_interviews': upcoming_interviews,
    }
    return render(request, 'tracker/dashboard.html', context)


@login_required
def application_list_view(request):
    apps = JobApplication.objects.filter(user=request.user).select_related('category').prefetch_related('tags')
    
    query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '').strip()
    category_filter = request.GET.get('category', '').strip()
    location_filter = request.GET.get('location', '').strip()

    if query:
        apps = apps.filter(Q(job_title__icontains=query) | Q(company_name__icontains=query) | Q(job_description__icontains=query))
    
    if status_filter:
        apps = apps.filter(status=status_filter)

    if category_filter:
        apps = apps.filter(category_id=category_filter)

    if location_filter:
        apps = apps.filter(location__icontains=location_filter)

    categories = Category.objects.all()
    
    context = {
        'applications': apps,
        'query': query,
        'status_filter': status_filter,
        'category_filter': category_filter,
        'location_filter': location_filter,
        'categories': categories,
        'status_choices': JobApplication.STATUS_CHOICES,
    }
    return render(request, 'tracker/application_list.html', context)


@login_required
def application_detail_view(request, pk):
    application = get_object_or_404(JobApplication, pk=pk, user=request.user)
    interviews = application.interviews.all()
    ai_analysis = getattr(application, 'ai_analysis', None)

    context = {
        'application': application,
        'interviews': interviews,
        'ai_analysis': ai_analysis,
    }
    return render(request, 'tracker/application_detail.html', context)


@login_required
def application_create_view(request):
    if request.method == 'POST':
        form = JobApplicationForm(request.POST)
        if form.is_valid():
            app = form.save(commit=False)
            app.user = request.user
            app.save()
            form.save_m2m() # for tags
            messages.success(request, f"Job application for '{app.job_title}' at {app.company_name} added successfully!")
            
            # Automatically trigger AI analysis if job description is provided
            if app.job_description and len(app.job_description.strip()) > 30:
                try:
                    res = analyze_job_description(app.job_title, app.company_name, app.job_description)
                    AIAnalysis.objects.update_or_create(
                        job_application=app,
                        defaults=res
                    )
                    messages.info(request, "AI Job Description Analysis generated automatically!")
                except Exception:
                    pass

            return redirect('application_detail', pk=app.pk)
        else:
            messages.error(request, "Error creating job application. Please check the inputs.")
    else:
        form = JobApplicationForm()
    
    return render(request, 'tracker/application_form.html', {'form': form, 'title': 'Add New Application'})


@login_required
def application_edit_view(request, pk):
    application = get_object_or_404(JobApplication, pk=pk, user=request.user)
    if request.method == 'POST':
        form = JobApplicationForm(request.POST, instance=application)
        if form.is_valid():
            app = form.save()
            messages.success(request, f"Updated '{app.job_title}' successfully!")
            return redirect('application_detail', pk=app.pk)
        else:
            messages.error(request, "Error updating job application.")
    else:
        form = JobApplicationForm(instance=application)
    
    return render(request, 'tracker/application_form.html', {'form': form, 'title': 'Edit Application', 'application': application})


@login_required
def application_delete_view(request, pk):
    application = get_object_or_404(JobApplication, pk=pk, user=request.user)
    if request.method == 'POST':
        title = application.job_title
        company = application.company_name
        application.delete()
        messages.success(request, f"Deleted application for '{title}' at {company}.")
        return redirect('application_list')
    return render(request, 'tracker/application_confirm_delete.html', {'application': application})


@login_required
def interview_create_view(request, app_pk):
    application = get_object_or_404(JobApplication, pk=app_pk, user=request.user)
    if request.method == 'POST':
        form = InterviewForm(request.POST)
        if form.is_valid():
            interview = form.save(commit=False)
            interview.job_application = application
            interview.save()

            # Update status to Interview if not already selected/interview
            if application.status not in [JobApplication.STATUS_INTERVIEW, JobApplication.STATUS_SELECTED]:
                application.status = JobApplication.STATUS_INTERVIEW
                application.save()

            messages.success(request, f"Scheduled {interview.interview_type} interview for {application.job_title}!")
            return redirect('application_detail', pk=application.pk)
    else:
        form = InterviewForm()
    
    return render(request, 'tracker/interview_form.html', {'form': form, 'application': application, 'title': 'Schedule Interview'})


@login_required
def interview_delete_view(request, pk):
    interview = get_object_or_404(Interview, pk=pk, job_application__user=request.user)
    app_pk = interview.job_application.pk
    interview.delete()
    messages.success(request, "Interview deleted successfully.")
    return redirect('application_detail', pk=app_pk)


@login_required
def ai_analysis_view(request, pk):
    application = get_object_or_404(JobApplication, pk=pk, user=request.user)
    
    if not application.job_description or len(application.job_description.strip()) < 15:
        messages.warning(request, "Please add a detailed Job Description to enable AI Analysis.")
        return redirect('application_edit', pk=application.pk)

    if request.method == 'POST' or not hasattr(application, 'ai_analysis'):
        res = analyze_job_description(application.job_title, application.company_name, application.job_description)
        analysis, _ = AIAnalysis.objects.update_or_create(
            job_application=application,
            defaults=res
        )
        messages.success(request, "AI Job Analysis generated successfully!")
    else:
        analysis = application.ai_analysis

    return render(request, 'tracker/ai_analysis.html', {
        'application': application,
        'analysis': analysis
    })
