"""
Django views for the diary app using Supabase backend
"""

from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib import messages
import json

from django_supabase_integration import (
    SupabaseAuth, DiaryEntry, UserProfile, 
    get_user_entries_for_view, search_user_entries, get_mood_statistics
)

# Authentication Views
def login_view(request):
    """Login page"""
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        user = SupabaseAuth.sign_in(email, password)
        if user:
            # Store user info in session
            request.session['user_id'] = user.id
            request.session['user_email'] = user.email
            messages.success(request, 'Successfully logged in!')
            return redirect('diary_home')
        else:
            messages.error(request, 'Invalid email or password')
    
    return render(request, 'diary/login.html')

def signup_view(request):
    """Signup page"""
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        full_name = request.POST.get('full_name')
        
        user = SupabaseAuth.sign_up(email, password, full_name)
        if user:
            request.session['user_id'] = user.id
            request.session['user_email'] = user.email
            messages.success(request, 'Account created successfully!')
            return redirect('diary_home')
        else:
            messages.error(request, 'Error creating account')
    
    return render(request, 'diary/signup.html')

def logout_view(request):
    """Logout"""
    SupabaseAuth.sign_out()
    request.session.flush()
    messages.success(request, 'Successfully logged out!')
    return redirect('login')

# Diary Views
def diary_home(request):
    """Main diary dashboard"""
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')
    
    # Get recent entries
    entries = get_user_entries_for_view(user_id, page=1, per_page=5)
    
    # Get mood statistics
    mood_stats = get_mood_statistics(user_id)
    
    context = {
        'entries': entries,
        'mood_stats': mood_stats,
        'user_email': request.session.get('user_email')
    }
    return render(request, 'diary/home.html', context)

def entry_list(request):
    """List all diary entries"""
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')
    
    page = int(request.GET.get('page', 1))
    search_query = request.GET.get('search', '')
    
    if search_query:
        entries = search_user_entries(user_id, search_query)
    else:
        entries = get_user_entries_for_view(user_id, page=page, per_page=10)
    
    context = {
        'entries': entries,
        'search_query': search_query,
        'page': page
    }
    return render(request, 'diary/entry_list.html', context)

def create_entry(request):
    """Create new diary entry"""
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')
    
    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')
        mood = request.POST.get('mood')
        tags = request.POST.get('tags', '').split(',')
        tags = [tag.strip() for tag in tags if tag.strip()]
        is_private = request.POST.get('is_private') == 'on'
        
        entry = DiaryEntry.create(
            user_id=user_id,
            title=title,
            content=content,
            mood=mood,
            tags=tags,
            is_private=is_private
        )
        
        if entry:
            messages.success(request, 'Entry created successfully!')
            return redirect('diary_home')
        else:
            messages.error(request, 'Error creating entry')
    
    return render(request, 'diary/create_entry.html')

def edit_entry(request, entry_id):
    """Edit existing diary entry"""
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')
    
    entry = DiaryEntry.get_by_id(entry_id, user_id)
    if not entry:
        messages.error(request, 'Entry not found')
        return redirect('diary_home')
    
    if request.method == 'POST':
        entry.title = request.POST.get('title')
        entry.content = request.POST.get('content')
        entry.mood = request.POST.get('mood')
        tags = request.POST.get('tags', '').split(',')
        entry.tags = [tag.strip() for tag in tags if tag.strip()]
        entry.is_private = request.POST.get('is_private') == 'on'
        
        if entry.save():
            messages.success(request, 'Entry updated successfully!')
            return redirect('diary_home')
        else:
            messages.error(request, 'Error updating entry')
    
    context = {
        'entry': entry.to_dict(),
        'tags_str': ', '.join(entry.tags)
    }
    return render(request, 'diary/edit_entry.html', context)

@require_http_methods(["DELETE"])
@csrf_exempt
def delete_entry(request, entry_id):
    """Delete diary entry (AJAX)"""
    user_id = request.session.get('user_id')
    if not user_id:
        return JsonResponse({'success': False, 'error': 'Not authenticated'}, status=401)
    
    entry = DiaryEntry.get_by_id(entry_id, user_id)
    if not entry:
        return JsonResponse({'success': False, 'error': 'Entry not found'}, status=404)
    
    if entry.delete():
        return JsonResponse({'success': True})
    else:
        return JsonResponse({'success': False, 'error': 'Error deleting entry'}, status=500)

# API Views for AJAX
def api_mood_stats(request):
    """API endpoint for mood statistics"""
    user_id = request.session.get('user_id')
    if not user_id:
        return JsonResponse({'error': 'Not authenticated'}, status=401)
    
    mood_stats = get_mood_statistics(user_id)
    return JsonResponse(mood_stats)

def api_search_entries(request):
    """API endpoint for searching entries"""
    user_id = request.session.get('user_id')
    if not user_id:
        return JsonResponse({'error': 'Not authenticated'}, status=401)
    
    query = request.GET.get('q', '')
    if not query:
        return JsonResponse({'entries': []})
    
    entries = search_user_entries(user_id, query)
    return JsonResponse({'entries': entries})

# Profile Views
def profile_view(request):
    """User profile page"""
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')
    
    profile = UserProfile.get_by_user_id(user_id)
    
    if request.method == 'POST':
        username = request.POST.get('username')
        full_name = request.POST.get('full_name')
        timezone = request.POST.get('timezone', 'UTC')
        
        # Update diary settings
        theme = request.POST.get('theme', 'light')
        privacy_default = request.POST.get('privacy_default') == 'on'
        diary_settings = {
            'theme': theme,
            'privacy_default': privacy_default
        }
        
        updated_profile = UserProfile.create_or_update(
            user_id=user_id,
            username=username,
            full_name=full_name,
            timezone=timezone,
            diary_settings=diary_settings
        )
        
        if updated_profile:
            messages.success(request, 'Profile updated successfully!')
        else:
            messages.error(request, 'Error updating profile')
        
        return redirect('profile')
    
    context = {
        'profile': profile.__dict__ if profile else {},
        'user_email': request.session.get('user_email')
    }
    return render(request, 'diary/profile.html', context)
