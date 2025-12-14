import os
from flask import Flask, render_template, redirect, url_for, flash, request, jsonify
from flask_login import LoginManager, login_required, current_user
from dotenv import load_dotenv
from apscheduler.schedulers.background import BackgroundScheduler
import atexit

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SESSION_SECRET', 'dev-secret-key')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///reminders.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

from models import db, User, Topic, Reminder, AISuggestion
db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'
login_manager.login_message = 'لطفاً ابتدا وارد شوید.'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

from auth import auth_bp
from topics import topics_bp
from reminders import reminders_bp
from ai_service import ai_bp
from scheduler import check_reminders, scheduler

app.register_blueprint(auth_bp)
app.register_blueprint(topics_bp)
app.register_blueprint(reminders_bp)
app.register_blueprint(ai_bp)

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/dashboard')
@login_required
def dashboard():
    topics = Topic.query.filter_by(user_id=current_user.id).all()
    upcoming_reminders = Reminder.query.join(Topic).filter(
        Topic.user_id == current_user.id
    ).order_by(Reminder.reminder_datetime.asc()).limit(10).all()
    suggestions = AISuggestion.query.filter_by(
        user_id=current_user.id, 
        status='pending'
    ).order_by(AISuggestion.created_at.desc()).limit(5).all()
    return render_template('dashboard.html', 
                         topics=topics, 
                         upcoming_reminders=upcoming_reminders,
                         suggestions=suggestions)

@app.route('/notifications')
@login_required
def get_notifications():
    from datetime import datetime, timedelta
    now = datetime.now()
    
    reminders = Reminder.query.join(Topic).filter(
        Topic.user_id == current_user.id,
        Reminder.is_notified == False,
        Reminder.reminder_datetime <= now + timedelta(minutes=1)
    ).all()
    
    notifications = []
    for reminder in reminders:
        notify_time = reminder.reminder_datetime - timedelta(minutes=reminder.notify_before)
        if notify_time <= now:
            notifications.append({
                'id': reminder.id,
                'title': reminder.title,
                'description': reminder.description,
                'topic': reminder.topic.name,
                'datetime': reminder.reminder_datetime.strftime('%Y-%m-%d %H:%M')
            })
            reminder.is_notified = True
    
    db.session.commit()
    return jsonify(notifications)

with app.app_context():
    db.create_all()
    
if not scheduler.running:
    scheduler.add_job(func=lambda: check_reminders(app), trigger="interval", minutes=1, id='check_reminders')
    scheduler.start()
    atexit.register(lambda: scheduler.shutdown())

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
