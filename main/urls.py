from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('download-resume/', views.download_resume, name='download_resume'),
    path('contact/', views.contact, name='contact'),
    path('api/download-count/', views.get_download_count, name='download_count'),
    path('api/track-page/', views.track_page_view, name='track_page'),
    path('api/social-links/', views.get_social_links, name='social_links'),
    path('api/dark-mode/', views.dark_mode_preference, name='dark_mode'),
]