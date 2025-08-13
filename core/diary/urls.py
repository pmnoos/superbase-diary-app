from django.urls import path
from . import views

urlpatterns = [
    # Authentication URLs
    path('', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),
    
    # Main diary URLs
    path('home/', views.diary_home, name='diary_home'),
    path('entries/', views.entry_list, name='entry_list'),
    path('create/', views.create_entry, name='create_entry'),
    path('edit/<int:entry_id>/', views.edit_entry, name='edit_entry'),
    path('delete/<int:entry_id>/', views.delete_entry, name='delete_entry'),
    
    # Profile
    path('profile/', views.profile_view, name='profile'),
    
    # API endpoints
    path('api/mood-stats/', views.api_mood_stats, name='api_mood_stats'),
    path('api/search/', views.api_search_entries, name='api_search_entries'),
]
