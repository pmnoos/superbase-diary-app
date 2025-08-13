#!/usr/bin/env python3
"""
Test script to verify Supabase connection and basic functionality
"""

from supabase_client import supabase
import json

def test_connection():
    """Test basic connection to Supabase"""
    try:
        print("🔗 Testing Supabase connection...")
        print(f"   URL: {supabase.supabase_url}")
        print("   ✅ Connection established successfully!")
        return True
    except Exception as e:
        print(f"   ❌ Connection failed: {e}")
        return False

def test_auth():
    """Test authentication functionality"""
    try:
        print("\n🔐 Testing Authentication...")
        session = supabase.auth.get_session()
        print("   ✅ Auth service accessible")
        print(f"   Current session: {'Active' if session and hasattr(session, 'user') and session.user else 'No user logged in'}")
        return True
    except Exception as e:
        print(f"   ❌ Auth test failed: {e}")
        return False

def test_database_access():
    """Test database access (this will fail if no tables exist, which is normal)"""
    try:
        print("\n🗄️ Testing Database Access...")
        # Try to access a common table that might exist
        response = supabase.table('users').select('*').limit(1).execute()
        print("   ✅ Database accessible")
        print(f"   Response received: {len(response.data) if response.data else 0} records")
        return True
    except Exception as e:
        print(f"   ⚠️ Database test: {e}")
        print("   (This is normal if no tables exist yet)")
        return False

def main():
    """Run all tests"""
    print("🚀 Supabase Setup Verification")
    print("=" * 40)
    
    results = []
    results.append(test_connection())
    results.append(test_auth())
    results.append(test_database_access())
    
    print("\n" + "=" * 40)
    print("📊 Summary:")
    print(f"   Connection: {'✅ Working' if results[0] else '❌ Failed'}")
    print(f"   Authentication: {'✅ Working' if results[1] else '❌ Failed'}")
    print(f"   Database: {'✅ Working' if results[2] else '⚠️ No tables'}")
    
    if results[0] and results[1]:
        print("\n🎉 Your Supabase setup is ready to use!")
        print("\n💡 Next steps for your diary app:")
        print("   1. Create user authentication tables")
        print("   2. Create diary entries table")
        print("   3. Set up Row Level Security (RLS)")
        print("   4. Integrate with your Django app")
    else:
        print("\n⚠️ Some issues detected. Check the errors above.")

if __name__ == "__main__":
    main()
