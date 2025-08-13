"""
Standalone Flask version of the diary app for immediate testing
This creates a simple web app you can run right now to see your diary in action
"""

from flask import Flask, render_template_string, request, redirect, url_for, session, flash, jsonify
import secrets
from supabase_client import supabase

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

# Simple HTML templates as strings (so we don't need separate files)
BASE_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>My Diary App</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    <style>
        .navbar-brand { font-weight: bold; color: #6c63ff !important; }
        .mood-badge { font-size: 0.8rem; padding: 0.25rem 0.5rem; }
        .entry-card { transition: transform 0.2s; }
        .entry-card:hover { transform: translateY(-2px); }
    </style>
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-light bg-white shadow-sm">
        <div class="container">
            <a class="navbar-brand" href="{{ url_for('home') }}">
                <i class="fas fa-book"></i> My Diary
            </a>
            {% if session.user_email %}
            <div class="navbar-nav ms-auto">
                <span class="navbar-text me-3">{{ session.user_email }}</span>
                <a class="btn btn-outline-danger btn-sm" href="{{ url_for('logout') }}">
                    <i class="fas fa-sign-out-alt"></i> Logout
                </a>
            </div>
            {% endif %}
        </div>
    </nav>

    <div class="container mt-4">
        {% with messages = get_flashed_messages() %}
            {% if messages %}
                {% for message in messages %}
                    <div class="alert alert-info alert-dismissible fade show" role="alert">
                        {{ message }}
                        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                    </div>
                {% endfor %}
            {% endif %}
        {% endwith %}

        {% block content %}{% endblock %}
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
"""

LOGIN_TEMPLATE = BASE_TEMPLATE.replace('{% block content %}{% endblock %}', """
<div class="row justify-content-center">
    <div class="col-md-6 col-lg-4">
        <div class="card shadow">
            <div class="card-body">
                <h2 class="card-title text-center mb-4">
                    <i class="fas fa-book text-primary"></i> My Diary
                </h2>
                <h5 class="text-center mb-4">Welcome!</h5>
                
                <form method="post">
                    <div class="mb-3">
                        <label for="email" class="form-label">Email</label>
                        <input type="email" class="form-control" id="email" name="email" required>
                    </div>
                    <div class="mb-3">
                        <label for="password" class="form-label">Password</label>
                        <input type="password" class="form-control" id="password" name="password" required>
                    </div>
                    <button type="submit" name="action" value="login" class="btn btn-primary w-100 mb-2">
                        <i class="fas fa-sign-in-alt"></i> Login
                    </button>
                    <button type="submit" name="action" value="signup" class="btn btn-outline-secondary w-100">
                        <i class="fas fa-user-plus"></i> Sign Up
                    </button>
                </form>
            </div>
        </div>
    </div>
</div>
""")

HOME_TEMPLATE = BASE_TEMPLATE.replace('{% block content %}{% endblock %}', """
<div class="d-flex justify-content-between align-items-center mb-4">
    <h1>Dashboard</h1>
    <a href="{{ url_for('create_entry') }}" class="btn btn-primary">
        <i class="fas fa-plus"></i> New Entry
    </a>
</div>

<div class="row mb-4">
    <div class="col-md-4">
        <div class="card text-center">
            <div class="card-body">
                <i class="fas fa-book fa-2x text-primary mb-2"></i>
                <h5 class="card-title">Welcome!</h5>
                <p class="card-text">Your personal diary</p>
            </div>
        </div>
    </div>
    <div class="col-md-8">
        <div class="card">
            <div class="card-header">
                <h6 class="mb-0">Quick Actions</h6>
            </div>
            <div class="card-body">
                <a href="{{ url_for('create_entry') }}" class="btn btn-primary me-2">
                    <i class="fas fa-pen"></i> Write Entry
                </a>
                <button class="btn btn-outline-info" onclick="testConnection()">
                    <i class="fas fa-database"></i> Test Database
                </button>
            </div>
        </div>
    </div>
</div>

<div class="row">
    <div class="col-12">
        <div class="card">
            <div class="card-body text-center py-5">
                <i class="fas fa-book-open fa-3x text-muted mb-3"></i>
                <h4>Your Diary Awaits</h4>
                <p class="text-muted">Once you set up the database schema, your entries will appear here!</p>
                <p class="text-info">
                    <strong>Next Step:</strong> Go to 
                    <a href="https://supabase.com/dashboard/project/jbyrwurjoorneyqtbhba/sql" target="_blank">
                        Supabase SQL Editor
                    </a> 
                    and run the schema from diary_app_schema.sql
                </p>
            </div>
        </div>
    </div>
</div>

<script>
function testConnection() {
    fetch('/test-connection')
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                alert('✅ Supabase connection working!\\n\\n' + data.message);
            } else {
                alert('❌ Connection issue:\\n\\n' + data.error);
            }
        });
}
</script>
""")

CREATE_ENTRY_TEMPLATE = BASE_TEMPLATE.replace('{% block content %}{% endblock %}', """
<div class="d-flex justify-content-between align-items-center mb-4">
    <h1>Write New Entry</h1>
    <a href="{{ url_for('home') }}" class="btn btn-outline-secondary">
        <i class="fas fa-arrow-left"></i> Back
    </a>
</div>

<div class="row">
    <div class="col-md-8">
        <form method="post">
            <div class="mb-3">
                <label for="title" class="form-label">Title</label>
                <input type="text" class="form-control" id="title" name="title" required>
            </div>
            
            <div class="mb-3">
                <label for="content" class="form-label">Content</label>
                <textarea class="form-control" id="content" name="content" rows="8" 
                         placeholder="What's on your mind today?"></textarea>
            </div>
            
            <div class="row">
                <div class="col-md-6">
                    <label for="mood" class="form-label">Mood</label>
                    <select class="form-select" id="mood" name="mood">
                        <option value="">Select your mood...</option>
                        <option value="happy">😊 Happy</option>
                        <option value="sad">😢 Sad</option>
                        <option value="excited">🤩 Excited</option>
                        <option value="calm">😌 Calm</option>
                        <option value="anxious">😰 Anxious</option>
                        <option value="grateful">🙏 Grateful</option>
                    </select>
                </div>
            </div>
            
            <button type="submit" class="btn btn-primary mt-3">
                <i class="fas fa-save"></i> Save Entry
            </button>
        </form>
    </div>
    
    <div class="col-md-4">
        <div class="card">
            <div class="card-header">
                <h6 class="mb-0">Database Status</h6>
            </div>
            <div class="card-body">
                <p class="text-warning">
                    <i class="fas fa-exclamation-triangle"></i>
                    Database tables not set up yet
                </p>
                <p class="small">
                    To save entries, run the SQL schema in your Supabase dashboard first.
                </p>
            </div>
        </div>
    </div>
</div>
""")

# Routes
@app.route('/')
def home():
    if 'user_email' not in session:
        return redirect(url_for('login'))
    return render_template_string(HOME_TEMPLATE)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        action = request.form.get('action')
        
        try:
            if action == 'signup':
                response = supabase.auth.sign_up({
                    "email": email,
                    "password": password
                })
                if response.user:
                    session['user_email'] = email
                    session['user_id'] = response.user.id
                    flash('Account created successfully! Check your email to confirm.')
                    return redirect(url_for('home'))
                else:
                    flash('Error creating account')
            else:  # login
                response = supabase.auth.sign_in_with_password({
                    "email": email,
                    "password": password
                })
                if response.user:
                    session['user_email'] = email
                    session['user_id'] = response.user.id
                    flash('Successfully logged in!')
                    return redirect(url_for('home'))
                else:
                    flash('Invalid email or password')
        except Exception as e:
            flash(f'Error: {str(e)}')
    
    return render_template_string(LOGIN_TEMPLATE)

@app.route('/logout')
def logout():
    try:
        supabase.auth.sign_out()
    except:
        pass
    session.clear()
    flash('Successfully logged out!')
    return redirect(url_for('login'))

@app.route('/create', methods=['GET', 'POST'])
def create_entry():
    if 'user_email' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        mood = request.form.get('mood')
        user_id = session.get('user_id')
        
        try:
            entry_data = {
                'user_id': user_id,
                'title': title,
                'content': content,
                'mood': mood,
                'is_private': True
            }
            
            response = supabase.table('diary_entries').insert(entry_data).execute()
            if response.data:
                flash('Entry created successfully!')
                return redirect(url_for('home'))
            else:
                flash('Error creating entry - make sure database tables are set up')
        except Exception as e:
            flash(f'Database error: {str(e)}. Please set up the database schema first.')
    
    return render_template_string(CREATE_ENTRY_TEMPLATE)

@app.route('/test-connection')
def test_connection():
    try:
        # Test basic connection
        session = supabase.auth.get_session()
        
        # Test database access
        try:
            response = supabase.table('diary_entries').select('*').limit(1).execute()
            return jsonify({
                'success': True, 
                'message': 'Connection working! Database tables are set up.'
            })
        except Exception as db_error:
            return jsonify({
                'success': True,
                'message': f'Connection working, but database tables need setup: {str(db_error)}'
            })
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

if __name__ == '__main__':
    print("🚀 Starting Your Diary App!")
    print("=" * 40)
    print("📱 Open your browser and go to:")
    print("   http://127.0.0.1:5000")
    print()
    print("💡 First time setup:")
    print("   1. Create an account or login")
    print("   2. Go to Supabase dashboard to set up database")
    print("   3. Start writing diary entries!")
    print("=" * 40)
    
    app.run(debug=True, host='127.0.0.1', port=5000)
