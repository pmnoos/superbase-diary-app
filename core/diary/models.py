"""
Django integration with Supabase for the diary app
This module provides Django models and utilities to work with Supabase
"""

import json
from datetime import datetime
from typing import List, Optional, Dict, Any
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from supabase_client import supabase

class SupabaseUser:
    """Wrapper for Supabase user to integrate with Django"""
    
    def __init__(self, user_data: dict):
        self.id = user_data.get('id')
        self.email = user_data.get('email')
        self.created_at = user_data.get('created_at')
        self.is_authenticated = True
        self.is_active = True
        self.is_anonymous = False

    def __str__(self):
        return self.email or str(self.id)

class DiaryEntry:
    """Model for diary entries using Supabase"""
    
    def __init__(self, data: dict = None):
        if data:
            self.id = data.get('id')
            self.user_id = data.get('user_id')
            self.title = data.get('title', '')
            self.content = data.get('content', '')
            self.mood = data.get('mood')
            self.tags = data.get('tags', [])
            self.is_private = data.get('is_private', True)
            self.created_at = data.get('created_at')
            self.updated_at = data.get('updated_at')
        else:
            # New entry
            self.id = None
            self.user_id = None
            self.title = ''
            self.content = ''
            self.mood = None
            self.tags = []
            self.is_private = True
            self.created_at = None
            self.updated_at = None

    @classmethod
    def create(cls, user_id: str, title: str, content: str = '', 
               mood: str = None, tags: List[str] = None, is_private: bool = True):
        """Create a new diary entry"""
        try:
            entry_data = {
                'user_id': user_id,
                'title': title,
                'content': content,
                'mood': mood,
                'tags': tags or [],
                'is_private': is_private
            }
            
            response = supabase.table('diary_entries').insert(entry_data).execute()
            if response.data:
                return cls(response.data[0])
            return None
        except Exception as e:
            print(f"Error creating diary entry: {e}")
            return None

    @classmethod
    def get_user_entries(cls, user_id: str, limit: int = 10, offset: int = 0):
        """Get diary entries for a specific user"""
        try:
            response = (supabase.table('diary_entries')
                       .select('*')
                       .eq('user_id', user_id)
                       .order('created_at', desc=True)
                       .range(offset, offset + limit - 1)
                       .execute())
            
            return [cls(entry) for entry in response.data]
        except Exception as e:
            print(f"Error fetching entries: {e}")
            return []

    @classmethod
    def get_by_id(cls, entry_id: int, user_id: str):
        """Get a specific diary entry by ID (with user verification)"""
        try:
            response = (supabase.table('diary_entries')
                       .select('*')
                       .eq('id', entry_id)
                       .eq('user_id', user_id)
                       .execute())
            
            if response.data:
                return cls(response.data[0])
            return None
        except Exception as e:
            print(f"Error fetching entry: {e}")
            return None

    def save(self):
        """Save the diary entry to Supabase"""
        try:
            entry_data = {
                'title': self.title,
                'content': self.content,
                'mood': self.mood,
                'tags': self.tags,
                'is_private': self.is_private
            }
            
            if self.id:
                # Update existing entry
                response = (supabase.table('diary_entries')
                           .update(entry_data)
                           .eq('id', self.id)
                           .eq('user_id', self.user_id)
                           .execute())
            else:
                # Create new entry
                entry_data['user_id'] = self.user_id
                response = supabase.table('diary_entries').insert(entry_data).execute()
                if response.data:
                    self.id = response.data[0]['id']
            
            return True
        except Exception as e:
            print(f"Error saving entry: {e}")
            return False

    def delete(self):
        """Delete the diary entry"""
        try:
            if self.id:
                supabase.table('diary_entries').delete().eq('id', self.id).eq('user_id', self.user_id).execute()
                return True
            return False
        except Exception as e:
            print(f"Error deleting entry: {e}")
            return False

    def to_dict(self):
        """Convert to dictionary for JSON serialization"""
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'mood': self.mood,
            'tags': self.tags,
            'is_private': self.is_private,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }

class UserProfile:
    """Model for user profiles using Supabase"""
    
    def __init__(self, data: dict = None):
        if data:
            self.id = data.get('id')
            self.username = data.get('username')
            self.full_name = data.get('full_name')
            self.avatar_url = data.get('avatar_url')
            self.timezone = data.get('timezone', 'UTC')
            self.diary_settings = data.get('diary_settings', {})
            self.created_at = data.get('created_at')
            self.updated_at = data.get('updated_at')

    @classmethod
    def get_by_user_id(cls, user_id: str):
        """Get user profile by user ID"""
        try:
            response = supabase.table('user_profiles').select('*').eq('id', user_id).execute()
            if response.data:
                return cls(response.data[0])
            return None
        except Exception as e:
            print(f"Error fetching user profile: {e}")
            return None

    @classmethod
    def create_or_update(cls, user_id: str, username: str = None, 
                        full_name: str = None, avatar_url: str = None, 
                        timezone: str = 'UTC', diary_settings: dict = None):
        """Create or update user profile"""
        try:
            profile_data = {
                'id': user_id,
                'username': username,
                'full_name': full_name,
                'avatar_url': avatar_url,
                'timezone': timezone,
                'diary_settings': diary_settings or {"theme": "light", "privacy_default": True}
            }
            
            # Remove None values
            profile_data = {k: v for k, v in profile_data.items() if v is not None}
            
            response = (supabase.table('user_profiles')
                       .upsert(profile_data)
                       .execute())
            
            if response.data:
                return cls(response.data[0])
            return None
        except Exception as e:
            print(f"Error creating/updating profile: {e}")
            return None

class SupabaseAuth:
    """Authentication utilities for Supabase"""
    
    @staticmethod
    def sign_up(email: str, password: str, full_name: str = None):
        """Sign up a new user"""
        try:
            response = supabase.auth.sign_up({
                "email": email,
                "password": password,
                "options": {
                    "data": {
                        "full_name": full_name
                    }
                }
            })
            
            if response.user:
                # Create user profile
                UserProfile.create_or_update(
                    user_id=response.user.id,
                    full_name=full_name
                )
                return SupabaseUser(response.user.__dict__)
            return None
        except Exception as e:
            print(f"Sign up error: {e}")
            return None

    @staticmethod
    def sign_in(email: str, password: str):
        """Sign in a user"""
        try:
            response = supabase.auth.sign_in_with_password({
                "email": email,
                "password": password
            })
            
            if response.user:
                return SupabaseUser(response.user.__dict__)
            return None
        except Exception as e:
            print(f"Sign in error: {e}")
            return None

    @staticmethod
    def sign_out():
        """Sign out the current user"""
        try:
            supabase.auth.sign_out()
            return True
        except Exception as e:
            print(f"Sign out error: {e}")
            return False

    @staticmethod
    def get_current_user():
        """Get the current authenticated user"""
        try:
            session = supabase.auth.get_session()
            if session and hasattr(session, 'user') and session.user:
                return SupabaseUser(session.user.__dict__)
            return None
        except Exception as e:
            print(f"Error getting current user: {e}")
            return None

    @staticmethod
    def reset_password(email: str):
        """Send password reset email"""
        try:
            supabase.auth.reset_password_email(email)
            return True
        except Exception as e:
            print(f"Password reset error: {e}")
            return False

# Utility functions for Django integration
def get_user_entries_for_view(user_id: str, page: int = 1, per_page: int = 10):
    """Get paginated diary entries for Django views"""
    offset = (page - 1) * per_page
    entries = DiaryEntry.get_user_entries(user_id, limit=per_page, offset=offset)
    return [entry.to_dict() for entry in entries]

def search_user_entries(user_id: str, query: str):
    """Search diary entries by title or content"""
    try:
        response = (supabase.table('diary_entries')
                   .select('*')
                   .eq('user_id', user_id)
                   .or_(f'title.ilike.%{query}%,content.ilike.%{query}%')
                   .order('created_at', desc=True)
                   .execute())
        
        return [DiaryEntry(entry).to_dict() for entry in response.data]
    except Exception as e:
        print(f"Search error: {e}")
        return []

def get_mood_statistics(user_id: str):
    """Get mood statistics for a user"""
    try:
        response = (supabase.table('diary_entries')
                   .select('mood')
                   .eq('user_id', user_id)
                   .not_.is_('mood', 'null')
                   .execute())
        
        moods = [entry['mood'] for entry in response.data]
        mood_counts = {}
        for mood in moods:
            mood_counts[mood] = mood_counts.get(mood, 0) + 1
        
        return mood_counts
    except Exception as e:
        print(f"Error getting mood statistics: {e}")
        return {}
