"""
Database schema setup for the diary app using Supabase
This script will create the necessary tables and set up Row Level Security (RLS)
"""

from supabase_client import supabase
import json

def create_diary_schema():
    """Create the database schema for the diary app"""
    
    # SQL to create the diary entries table
    diary_entries_sql = """
    -- Create diary_entries table
    CREATE TABLE IF NOT EXISTS diary_entries (
        id BIGSERIAL PRIMARY KEY,
        user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
        title VARCHAR(255) NOT NULL,
        content TEXT,
        mood VARCHAR(50), -- happy, sad, excited, calm, etc.
        tags TEXT[], -- array of tags
        is_private BOOLEAN DEFAULT true,
        created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
        updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
    );

    -- Create an index on user_id for faster queries
    CREATE INDEX IF NOT EXISTS idx_diary_entries_user_id ON diary_entries(user_id);
    CREATE INDEX IF NOT EXISTS idx_diary_entries_created_at ON diary_entries(created_at);

    -- Enable Row Level Security
    ALTER TABLE diary_entries ENABLE ROW LEVEL SECURITY;

    -- Create RLS policies
    -- Users can only see their own entries
    CREATE POLICY "Users can view own entries" ON diary_entries
        FOR SELECT USING (auth.uid() = user_id);

    -- Users can only insert their own entries
    CREATE POLICY "Users can insert own entries" ON diary_entries
        FOR INSERT WITH CHECK (auth.uid() = user_id);

    -- Users can only update their own entries
    CREATE POLICY "Users can update own entries" ON diary_entries
        FOR UPDATE USING (auth.uid() = user_id);

    -- Users can only delete their own entries
    CREATE POLICY "Users can delete own entries" ON diary_entries
        FOR DELETE USING (auth.uid() = user_id);
    """

    # SQL to create user profiles table (optional - for additional user info)
    user_profiles_sql = """
    -- Create user_profiles table
    CREATE TABLE IF NOT EXISTS user_profiles (
        id UUID REFERENCES auth.users(id) ON DELETE CASCADE PRIMARY KEY,
        username VARCHAR(50) UNIQUE,
        full_name VARCHAR(100),
        avatar_url TEXT,
        timezone VARCHAR(50) DEFAULT 'UTC',
        diary_settings JSONB DEFAULT '{"theme": "light", "privacy_default": true}',
        created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
        updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
    );

    -- Enable RLS
    ALTER TABLE user_profiles ENABLE ROW LEVEL SECURITY;

    -- RLS policies for user_profiles
    CREATE POLICY "Users can view own profile" ON user_profiles
        FOR SELECT USING (auth.uid() = id);

    CREATE POLICY "Users can update own profile" ON user_profiles
        FOR UPDATE USING (auth.uid() = id);

    CREATE POLICY "Users can insert own profile" ON user_profiles
        FOR INSERT WITH CHECK (auth.uid() = id);
    """

    # SQL to create categories table (optional)
    categories_sql = """
    -- Create categories table
    CREATE TABLE IF NOT EXISTS categories (
        id BIGSERIAL PRIMARY KEY,
        user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
        name VARCHAR(100) NOT NULL,
        color VARCHAR(7) DEFAULT '#3B82F6', -- hex color
        created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
    );

    -- Enable RLS
    ALTER TABLE categories ENABLE ROW LEVEL SECURITY;

    -- RLS policies
    CREATE POLICY "Users can manage own categories" ON categories
        FOR ALL USING (auth.uid() = user_id);

    -- Index
    CREATE INDEX IF NOT EXISTS idx_categories_user_id ON categories(user_id);
    """

    # Function to auto-update updated_at timestamps
    trigger_sql = """
    -- Function to update updated_at timestamp
    CREATE OR REPLACE FUNCTION update_updated_at_column()
    RETURNS TRIGGER AS $$
    BEGIN
        NEW.updated_at = NOW();
        RETURN NEW;
    END;
    $$ language 'plpgsql';

    -- Triggers for auto-updating timestamps
    DROP TRIGGER IF EXISTS update_diary_entries_updated_at ON diary_entries;
    CREATE TRIGGER update_diary_entries_updated_at
        BEFORE UPDATE ON diary_entries
        FOR EACH ROW
        EXECUTE FUNCTION update_updated_at_column();

    DROP TRIGGER IF EXISTS update_user_profiles_updated_at ON user_profiles;
    CREATE TRIGGER update_user_profiles_updated_at
        BEFORE UPDATE ON user_profiles
        FOR EACH ROW
        EXECUTE FUNCTION update_updated_at_column();
    """

    try:
        print("🗄️ Creating diary app database schema...")
        
        # Execute the SQL commands
        print("   📝 Creating diary_entries table...")
        supabase.rpc('execute_sql', {'sql': diary_entries_sql}).execute()
        
        print("   👤 Creating user_profiles table...")
        supabase.rpc('execute_sql', {'sql': user_profiles_sql}).execute()
        
        print("   🏷️ Creating categories table...")
        supabase.rpc('execute_sql', {'sql': categories_sql}).execute()
        
        print("   ⚡ Setting up triggers...")
        supabase.rpc('execute_sql', {'sql': trigger_sql}).execute()
        
        print("   ✅ Database schema created successfully!")
        return True
        
    except Exception as e:
        print(f"   ❌ Error creating schema: {e}")
        print("   💡 You may need to run these SQL commands manually in your Supabase dashboard")
        return False

def test_schema():
    """Test the created schema"""
    try:
        print("\n🧪 Testing database schema...")
        
        # Test if tables exist by trying to query them
        tables_to_test = ['diary_entries', 'user_profiles', 'categories']
        
        for table in tables_to_test:
            try:
                response = supabase.table(table).select('*').limit(1).execute()
                print(f"   ✅ Table '{table}' is accessible")
            except Exception as e:
                print(f"   ❌ Table '{table}' error: {e}")
        
        return True
    except Exception as e:
        print(f"   ❌ Schema test failed: {e}")
        return False

def main():
    print("🚀 Diary App Database Setup")
    print("=" * 40)
    
    # Note: The RPC method might not work directly, so we'll provide the SQL for manual execution
    print("\n⚠️ Note: You may need to run the SQL manually in your Supabase dashboard")
    print("   Go to: https://supabase.com/dashboard/project/jbyrwurjoorneyqtbhba/sql")
    
    # Create a SQL file for manual execution
    create_sql_file()
    
    # Test what we can access
    test_schema()

def create_sql_file():
    """Create a SQL file that can be executed manually in Supabase dashboard"""
    
    sql_content = """-- Diary App Database Schema
-- Execute this in your Supabase SQL editor

-- 1. Create diary_entries table
CREATE TABLE IF NOT EXISTS diary_entries (
    id BIGSERIAL PRIMARY KEY,
    user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    content TEXT,
    mood VARCHAR(50),
    tags TEXT[],
    is_private BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 2. Create indexes
CREATE INDEX IF NOT EXISTS idx_diary_entries_user_id ON diary_entries(user_id);
CREATE INDEX IF NOT EXISTS idx_diary_entries_created_at ON diary_entries(created_at);

-- 3. Enable Row Level Security
ALTER TABLE diary_entries ENABLE ROW LEVEL SECURITY;

-- 4. Create RLS policies for diary_entries
CREATE POLICY "Users can view own entries" ON diary_entries
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own entries" ON diary_entries
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update own entries" ON diary_entries
    FOR UPDATE USING (auth.uid() = user_id);

CREATE POLICY "Users can delete own entries" ON diary_entries
    FOR DELETE USING (auth.uid() = user_id);

-- 5. Create user_profiles table
CREATE TABLE IF NOT EXISTS user_profiles (
    id UUID REFERENCES auth.users(id) ON DELETE CASCADE PRIMARY KEY,
    username VARCHAR(50) UNIQUE,
    full_name VARCHAR(100),
    avatar_url TEXT,
    timezone VARCHAR(50) DEFAULT 'UTC',
    diary_settings JSONB DEFAULT '{"theme": "light", "privacy_default": true}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 6. Enable RLS for user_profiles
ALTER TABLE user_profiles ENABLE ROW LEVEL SECURITY;

-- 7. RLS policies for user_profiles
CREATE POLICY "Users can view own profile" ON user_profiles
    FOR SELECT USING (auth.uid() = id);

CREATE POLICY "Users can update own profile" ON user_profiles
    FOR UPDATE USING (auth.uid() = id);

CREATE POLICY "Users can insert own profile" ON user_profiles
    FOR INSERT WITH CHECK (auth.uid() = id);

-- 8. Create categories table
CREATE TABLE IF NOT EXISTS categories (
    id BIGSERIAL PRIMARY KEY,
    user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    color VARCHAR(7) DEFAULT '#3B82F6',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 9. Enable RLS for categories
ALTER TABLE categories ENABLE ROW LEVEL SECURITY;

-- 10. RLS policies for categories
CREATE POLICY "Users can manage own categories" ON categories
    FOR ALL USING (auth.uid() = user_id);

-- 11. Create index for categories
CREATE INDEX IF NOT EXISTS idx_categories_user_id ON categories(user_id);

-- 12. Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- 13. Triggers for auto-updating timestamps
DROP TRIGGER IF EXISTS update_diary_entries_updated_at ON diary_entries;
CREATE TRIGGER update_diary_entries_updated_at
    BEFORE UPDATE ON diary_entries
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS update_user_profiles_updated_at ON user_profiles;
CREATE TRIGGER update_user_profiles_updated_at
    BEFORE UPDATE ON user_profiles
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();
"""

    with open('diary_app_schema.sql', 'w') as f:
        f.write(sql_content)
    
    print("📄 Created 'diary_app_schema.sql' file")
    print("   Copy and paste this into your Supabase SQL editor:")
    print("   https://supabase.com/dashboard/project/jbyrwurjoorneyqtbhba/sql")

if __name__ == "__main__":
    main()
