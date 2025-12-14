# یادآور شخصی - Personal Reminder Application

## Overview
A personal reminder application with topic-based organization, Persian (Farsi) language support, and AI-powered suggestions.

## Features
- User authentication (registration/login with email or Iranian phone number)
- Topic-based reminder organization (e.g., درس، دارو، غذا)
- Reminder management with customizable notification timing
- AI-powered suggestions using OpenAI API
- Background scheduler for automatic notifications
- Full RTL Persian language interface

## Tech Stack
- **Backend**: Python Flask
- **Database**: SQLite with SQLAlchemy ORM
- **Authentication**: Flask-Login with Werkzeug password hashing
- **Scheduler**: APScheduler for background tasks
- **AI**: OpenAI GPT-4o for smart suggestions
- **Frontend**: HTML5, CSS3 (RTL), Vanilla JavaScript

## Project Structure
```
├── app.py              # Main Flask application
├── models.py           # Database models (User, Topic, Reminder, AISuggestion)
├── auth.py             # Authentication routes
├── topics.py           # Topic management routes
├── reminders.py        # Reminder management routes
├── ai_service.py       # AI suggestion service
├── scheduler.py        # Background task scheduler
├── templates/          # Jinja2 HTML templates
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── topics/
│   ├── reminders/
│   └── ai/
└── static/
    ├── style.css
    └── script.js
```

## Running the Application
The application runs on port 5000:
```bash
python app.py
```

## Environment Variables
- `SESSION_SECRET`: Flask session secret key (required)
- `OPENAI_API_KEY`: OpenAI API key for AI suggestions (optional, falls back to rule-based suggestions)

## User Preferences
- Language: Persian (Farsi)
- UI Direction: RTL (Right-to-Left)
- Date Format: YYYY/MM/DD

## Recent Changes
- Initial project setup (December 2025)
- Created full authentication system
- Implemented topic and reminder CRUD operations
- Added AI suggestion service with OpenAI integration
- Created responsive RTL Persian frontend
