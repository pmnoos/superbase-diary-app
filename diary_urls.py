"""
URL patterns for the diary app
"""

from django.urls import path
from . import diary_views

urlpatterns = [
    # Authentication URLs
    path('', diary_views.login_view, name='login'),
    path('signup/', diary_views.signup_view, name='signup'),
    path('logout/', diary_views.logout_view, name='logout'),
    
    # Main diary URLs
    path('home/', diary_views.diary_home, name='diary_home'),
    path('entries/', diary_views.entry_list, name='entry_list'),
    path('create/', diary_views.create_entry, name='create_entry'),
    path('edit/<int:entry_id>/', diary_views.edit_entry, name='edit_entry'),
    path('delete/<int:entry_id>/', diary_views.delete_entry, name='delete_entry'),
    
    # Profile
    path('profile/', diary_views.profile_view, name='profile'),
    
    # API endpoints
    path('api/mood-stats/', diary_views.api_mood_stats, name='api_mood_stats'),
    path('api/search/', diary_views.api_search_entries, name='api_search_entries'),
]
