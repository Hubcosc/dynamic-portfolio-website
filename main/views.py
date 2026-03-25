from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse, JsonResponse
from django.core.mail import send_mail
from django.conf import settings
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
import json

from .models import (
    Profile, Project, Certificate, ContactMessage, 
    ResumeDownload, Visitor
)

def home(request):
    """Main portfolio page"""
    # Get profile (assuming only one)
    profile = Profile.objects.first()
    
    # Get all projects with their screenshots
    projects = Project.objects.prefetch_related('screenshots').all()
    
    # Get all certificates
    certificates = Certificate.objects.all()
    
    # Track visitor
    if request.method == "GET":
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        
        Visitor.objects.create(
            ip_address=ip,
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            page_visited=request.path
        )
    
    context = {
        'profile': profile,
        'projects': projects,
        'certificates': certificates,
    }
    
    return render(request, 'index.html', context)

def download_resume(request):
    """Handle resume download with counter"""
    profile = Profile.objects.first()
    
    if profile and profile.resume_file:
        # Update download counter
        download_counter, created = ResumeDownload.objects.get_or_create(pk=1)
        download_counter.download_count += 1
        download_counter.last_downloaded = timezone.now()
        download_counter.save()
        
        # Serve the file
        response = HttpResponse(profile.resume_file, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{profile.name}_Resume.pdf"'
        return response
    
    return HttpResponse("Resume not found", status=404)

@require_POST
def contact(request):
    """Handle contact form submission"""
    try:
        data = json.loads(request.body)
        
        # Save to database
        message = ContactMessage.objects.create(
            name=data.get('name'),
            email=data.get('email'),
            subject=data.get('subject'),
            message=data.get('message')
        )
        
        # Send email notification
        profile = Profile.objects.first()
        if profile and profile.email:
            send_mail(
                subject=f"Portfolio Contact: {data.get('subject')}",
                message=f"From: {data.get('name')} ({data.get('email')})\n\n{data.get('message')}",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[profile.email],
                fail_silently=True,
            )
        
        return JsonResponse({
            'status': 'success',
            'message': 'Your message has been sent!'
        })
        
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': str(e)
        }, status=400)

def get_download_count(request):
    """API endpoint to get resume download count"""
    try:
        counter = ResumeDownload.objects.get(pk=1)
        return JsonResponse({
            'count': counter.download_count,
            'last_downloaded': counter.last_downloaded
        })
    except ResumeDownload.DoesNotExist:
        return JsonResponse({'count': 0})

def track_page_view(request):
    """Track page views for analytics"""
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
            if x_forwarded_for:
                ip = x_forwarded_for.split(',')[0]
            else:
                ip = request.META.get('REMOTE_ADDR')
            
            Visitor.objects.create(
                ip_address=ip,
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
                page_visited=data.get('page', '/')
            )
            
            return JsonResponse({'status': 'success'})
        except:
            pass
    
    return JsonResponse({'status': 'error'}, status=400)

def get_social_links(request):
    """API endpoint to get social links"""
    profile = Profile.objects.first()
    if profile:
        return JsonResponse({
            'github': profile.github_url,
            'linkedin': profile.linkedin_url,
            'twitter': profile.twitter_url,
            'stackoverflow': profile.stackoverflow_url,
            'email': profile.email
        })
    return JsonResponse({})

def dark_mode_preference(request):
    """Save user dark mode preference in session"""
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            request.session['dark_mode'] = data.get('dark_mode', False)
            return JsonResponse({'status': 'success'})
        except:
            pass
    return JsonResponse({'status': 'error'}, status=400)