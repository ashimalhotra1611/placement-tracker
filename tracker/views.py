import re
from .ai import ai_feedback
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.http import JsonResponse
import json
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Count, Q
from .models import Application
from .forms import ApplicationForm, ResumeMatchForm
from .matcher import extract_text, match_resume
from django.utils import timezone

def signup(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('application_list')
    else:
        form = UserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})


@login_required
def application_list(request):
    user_applications = Application.objects.filter(user=request.user)
    summary = user_applications.aggregate(
        total=Count('pk'),
        interviews=Count('pk', filter=Q(status='interview')),
        offers=Count('pk', filter=Q(status='offer')),
        rejected=Count('pk', filter=Q(status='rejected')),
    )
    applications = user_applications

    q = request.GET.get('q', '').strip()
    status = request.GET.get('status', '')

    if q:
        applications = applications.filter(Q(company__icontains=q) | Q(role__icontains=q))
    if status:
        applications = applications.filter(status=status)

    applications = applications.order_by('-applied_date')
    return render(request, 'tracker/application_list.html', {
        'applications': applications,
        'q': q,
        'status': status,
        'status_choices': Application.STATUS_CHOICES,
        'summary': summary,
    })


@login_required
def add_application(request):
    if request.method == 'POST':
        form = ApplicationForm(request.POST)
        if form.is_valid():
            application = form.save(commit=False)
            application.user = request.user
            application.save()
            return redirect('application_list')
    else:
        form = ApplicationForm()
    return render(request, 'tracker/add_application.html', {'form': form})


@login_required
def edit_application(request, pk):
    application = get_object_or_404(Application, pk=pk, user=request.user)
    if request.method == 'POST':
        form = ApplicationForm(request.POST, instance=application)
        if form.is_valid():
            form.save()
            return redirect('application_list')
    else:
        form = ApplicationForm(instance=application)
    return render(request, 'tracker/add_application.html', {'form': form})


@login_required
def delete_application(request, pk):
    application = get_object_or_404(Application, pk=pk, user=request.user)
    if request.method == 'POST':
        application.delete()
        return redirect('application_list')
    return render(request, 'tracker/confirm_delete.html', {'application': application})


@login_required
@require_POST
def update_application_prep(request, pk):
    application = get_object_or_404(Application, pk=pk, user=request.user)
    application.interview_round = request.POST.get('interview_round', '').strip()
    application.job_link = request.POST.get('job_link', '').strip()
    application.notes = request.POST.get('notes', '').strip()

    checklist_raw = request.POST.get('prep_checklist', '[]')
    try:
        checklist = json.loads(checklist_raw)
        if not isinstance(checklist, list):
            checklist = []
    except json.JSONDecodeError:
        checklist = []
    application.prep_checklist = checklist
    application.save(update_fields=[
        'interview_round', 'job_link', 'notes', 'prep_checklist',
    ])
    return JsonResponse({'ok': True})

@login_required
def dashboard(request):
    applications = Application.objects.filter(user=request.user)
    today = timezone.localdate()
    context = {
        'total': applications.count(),
        'applied': applications.filter(status='applied').count(),
        'interview': applications.filter(status='interview').count(),
        'offer': applications.filter(status='offer').count(),
        'rejected': applications.filter(status='rejected').count(),
        'recent': applications.order_by('-applied_date')[:5],
        'upcoming': applications.filter(interview_date__gte=today).order_by('interview_date')[:5],
    }
    return render(request, 'tracker/dashboard.html', context)

@login_required
def resume_matcher(request):
    result = None
    error = None
    if request.method == 'POST':
        form = ResumeMatchForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                resume_text = extract_text(form.cleaned_data['resume'])
            except Exception:
                resume_text = ''
            if not resume_text.strip():
                               error = 'Could not read text from this resume. Please upload a text-based PDF (not a scanned image).'
            else:
                percent, matched, missing, total = match_resume(
                    resume_text, form.cleaned_data['job_description']
                )
                                # email aur phone number Gemini ko mat bhejo
                safe_text = re.sub(r'\S+@\S+|\+?\d[\d\s-]{8,}\d', '', resume_text)
                result = {
                    'percent': percent,
                    'matched': matched,
                    'missing': missing,
                    'total': total,
                    'ai_feedback': ai_feedback(safe_text, form.cleaned_data['job_description']),
                }
    else:
        form = ResumeMatchForm()
    return render(request, 'tracker/resume_matcher.html', {
        'form': form,
        'result': result,
        'error': error,
    })