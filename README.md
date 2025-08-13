# My Diary App

A personal diary application built with Django and Supabase.

## Features

- 🔐 **Secure Authentication** - Powered by Supabase Auth
- 📝 **Rich Diary Entries** - Write and organize your thoughts
- 😊 **Mood Tracking** - Track your emotional journey
- 🏷️ **Tags & Categories** - Organize your entries
- 🔒 **Privacy Controls** - Keep entries private or share
- 📱 **Mobile Responsive** - Works on all devices
- ☁️ **Cloud Sync** - Access from anywhere
- 🚀 **Real-time Updates** - Instant synchronization

## Tech Stack

- **Frontend**: Django Templates + Bootstrap 5
- **Backend**: Django 5.2.5
- **Database**: Supabase (PostgreSQL)
- **Authentication**: Supabase Auth
- **Deployment**: Vercel
- **Styling**: Bootstrap 5 + Custom CSS

## Live Demo

🌐 **Coming Soon**: Will be deployed on Vercel

## Local Development

1. Clone the repository:
```bash
git clone https://github.com/pmnoos/superbase-diary-app.git
cd superbase-diary-app
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
Create a `.env` file with:
```
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key
```

5. Run the development server:
```bash
python manage.py runserver
```

6. Visit `http://127.0.0.1:8000/`

## Database Setup

Execute the SQL schema in your Supabase dashboard:
1. Go to your Supabase SQL editor
2. Run the commands in `diary_app_schema.sql`

## Deployment

This app is configured for easy deployment on:
- ✅ **Vercel** (Recommended)
- ✅ **Railway**
- ✅ **Heroku**

## Project Structure

```
diary-app/
├── core/                 # Django project
│   ├── core/            # Settings
│   ├── diary/           # Main app
│   ├── templates/       # HTML templates
│   ├── static/          # CSS, JS, images
│   ├── requirements.txt # Dependencies
│   ├── vercel.json     # Vercel config
│   └── manage.py       # Django management
├── diary_app_schema.sql # Database schema
└── README.md           # This file
```

## Contributing

This is a personal project, but feel free to fork and customize for your own use!

## License

MIT License - Feel free to use for personal projects.

## Contact

Built with ❤️ for personal journaling and reflection.
