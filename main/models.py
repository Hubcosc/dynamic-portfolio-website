from django.db import models
from django.utils import timezone
from django.core.validators import FileExtensionValidator
import uuid

class Profile(models.Model):
    """Single profile instance for the portfolio"""
    name = models.CharField(max_length=100)
    title = models.CharField(max_length=200, help_text="Your job title")
    profile_picture = models.ImageField(
        upload_to='profile/',
        validators=[FileExtensionValidator(['jpg', 'jpeg', 'png'])]
    )
    bio = models.TextField(help_text="Short bio for hero section")
    about_paragraph = models.TextField(help_text="Detailed about me paragraph")
    resume_file = models.FileField(
        upload_to='resumes/',
        validators=[FileExtensionValidator(['pdf'])]
    )
    github_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    twitter_url = models.URLField(blank=True)
    stackoverflow_url = models.URLField(blank=True)
    email = models.EmailField()
    
    class Meta:
        verbose_name = "Profile"
        verbose_name_plural = "Profile"

    def __str__(self):
        return self.name

class Project(models.Model):
    """Project model with multiple screenshots"""
    name = models.CharField(max_length=200)
    description = models.TextField()
    technologies = models.CharField(max_length=500, blank=True)
    github_link = models.URLField(blank=True)
    live_demo_link = models.URLField(blank=True)
    order = models.IntegerField(default=0, help_text="Display order")
    created_date = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['order', '-created_date']

    def __str__(self):
        return self.name

class ProjectScreenshot(models.Model):
    """Multiple screenshots per project"""
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='screenshots')
    image = models.ImageField(
        upload_to='projects/',
        validators=[FileExtensionValidator(['jpg', 'jpeg', 'png'])]
    )
    caption = models.CharField(max_length=200, blank=True)
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.project.name} - Screenshot {self.order}"

class Certificate(models.Model):
    """Certificate model"""
    title = models.CharField(max_length=200)
    issuer = models.CharField(max_length=200)
    date_issued = models.DateField()
    description = models.TextField()
    certificate_image = models.ImageField(
        upload_to='certificates/',
        validators=[FileExtensionValidator(['jpg', 'jpeg', 'png'])]
    )
    credential_url = models.URLField(blank=True)
    order = models.IntegerField(default=0)
    
    class Meta:
        ordering = ['-date_issued', 'order']

    def __str__(self):
        return self.title

class ContactMessage(models.Model):
    """Contact form submissions"""
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    created_date = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-created_date']

    def __str__(self):
        return f"{self.name} - {self.subject}"

class ResumeDownload(models.Model):
    """Track resume downloads"""
    download_count = models.IntegerField(default=0)
    last_downloaded = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = "Resume Download Counter"
        verbose_name_plural = "Resume Download Counter"

    def __str__(self):
        return f"Downloads: {self.download_count}"

class Visitor(models.Model):
    """Analytics - track visitors"""
    session_id = models.UUIDField(default=uuid.uuid4, editable=False)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField()
    page_visited = models.CharField(max_length=200)
    visited_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['-visited_at']

    def __str__(self):
        return f"{self.ip_address} - {self.visited_at}"