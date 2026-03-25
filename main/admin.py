from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Profile, Project, ProjectScreenshot, Certificate,
    ContactMessage, ResumeDownload, Visitor
)

class ProjectScreenshotInline(admin.TabularInline):
    """Inline admin for project screenshots"""
    model = ProjectScreenshot
    extra = 5
    fields = ['image', 'caption', 'order']
    
    def get_extra(self, request, obj=None, **kwargs):
        """Always show 5 empty forms"""
        return 5

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['name', 'title', 'email']
    fieldsets = (
        ('Personal Info', {
            'fields': ('name', 'title', 'profile_picture', 'bio', 'about_paragraph')
        }),
        ('Resume', {
            'fields': ('resume_file',)
        }),
        ('Social Links', {
            'fields': ('github_url', 'linkedin_url', 'twitter_url', 'stackoverflow_url', 'email')
        }),
    )

    def has_add_permission(self, request):
        """Only allow one profile instance"""
        return Profile.objects.count() == 0

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'technologies', 'order', 'created_date']
    list_editable = ['order']
    search_fields = ['name', 'description', 'technologies']
    list_filter = ['created_date']
    inlines = [ProjectScreenshotInline]
    
    fieldsets = (
        ('Project Info', {
            'fields': ('name', 'description', 'technologies', 'order')
        }),
        ('Links', {
            'fields': ('github_link', 'live_demo_link')
        }),
    )

@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ['title', 'issuer', 'date_issued', 'order']
    list_editable = ['order']
    search_fields = ['title', 'issuer', 'description']
    list_filter = ['date_issued', 'issuer']
    
    def image_preview(self, obj):
        if obj.certificate_image:
            return format_html('<img src="{}" style="max-height: 50px;" />', obj.certificate_image.url)
        return "No Image"
    image_preview.short_description = 'Preview'

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'subject', 'created_date', 'is_read']
    list_filter = ['is_read', 'created_date']
    search_fields = ['name', 'email', 'subject', 'message']
    readonly_fields = ['name', 'email', 'subject', 'message', 'created_date']
    actions = ['mark_as_read', 'mark_as_unread']
    
    def mark_as_read(self, request, queryset):
        queryset.update(is_read=True)
    mark_as_read.short_description = "Mark selected messages as read"
    
    def mark_as_unread(self, request, queryset):
        queryset.update(is_read=False)
    mark_as_unread.short_description = "Mark selected messages as unread"

@admin.register(ResumeDownload)
class ResumeDownloadAdmin(admin.ModelAdmin):
    list_display = ['download_count', 'last_downloaded']
    readonly_fields = ['download_count', 'last_downloaded']
    
    def has_add_permission(self, request):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False

@admin.register(Visitor)
class VisitorAdmin(admin.ModelAdmin):
    list_display = ['ip_address', 'page_visited', 'visited_at']
    list_filter = ['page_visited', 'visited_at']
    search_fields = ['ip_address', 'user_agent']
    readonly_fields = ['session_id', 'ip_address', 'user_agent', 'page_visited', 'visited_at']
    
    def has_add_permission(self, request):
        return False