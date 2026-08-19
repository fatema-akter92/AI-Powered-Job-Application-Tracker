from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import JobApplication, Interview, Category, Tag


class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email Address'}))
    first_name = forms.CharField(max_length=30, required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'}))
    last_name = forms.CharField(max_length=30, required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'}))

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            if field != 'email' and field != 'first_name' and field != 'last_name':
                self.fields[field].widget.attrs.update({'class': 'form-control', 'placeholder': field.replace('_', ' ').title()})


class JobApplicationForm(forms.ModelForm):
    tags_input = forms.CharField(
        required=False,
        help_text="Enter comma-separated tags (e.g. Remote, High Priority, Referral)",
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Remote, Referral, High Priority'})
    )

    class Meta:
        model = JobApplication
        fields = [
            'job_title', 'company_name', 'category', 'location',
            'salary', 'job_url', 'status', 'application_date',
            'job_description', 'notes'
        ]
        widgets = {
            'job_title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Senior Django Developer'}),
            'company_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. TechCorp Inc.'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. San Francisco, CA / Remote'}),
            'salary': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. $120,000 - $140,000'}),
            'job_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://company.com/jobs/123'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'application_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'job_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 6, 'placeholder': 'Paste full job description here for AI analysis...'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Personal notes, recruiter contact info, follow-up dates...'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            existing_tags = self.instance.tags.values_list('name', flat=True)
            self.fields['tags_input'].initial = ", ".join(existing_tags)

    def save(self, commit=True):
        instance = super().save(commit=commit)
        if commit:
            self._save_tags(instance)
        return instance

    def _save_tags(self, instance):
        tags_str = self.cleaned_data.get('tags_input', '')
        tag_names = [t.strip() for t in tags_str.split(',') if t.strip()]
        instance.tags.clear()
        for name in tag_names:
            slug = name.lower().replace(' ', '-')
            tag, _ = Tag.objects.get_or_create(name=name, defaults={'slug': slug})
            instance.tags.add(tag)


class InterviewForm(forms.ModelForm):
    class Meta:
        model = Interview
        fields = ['interview_type', 'interview_date', 'meeting_link', 'notes']
        widgets = {
            'interview_type': forms.Select(attrs={'class': 'form-select'}),
            'interview_date': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'meeting_link': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://zoom.us/j/123456789'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Preparation notes, interviewer names, key topics to discuss...'}),
        }
