from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime, timedelta

scheduler = BackgroundScheduler()

def check_reminders(app):
    with app.app_context():
        from models import db, Reminder, Topic
        
        now = datetime.now()
        
        reminders = Reminder.query.join(Topic).filter(
            Reminder.is_notified == False,
            Reminder.is_completed == False
        ).all()
        
        for reminder in reminders:
            notify_time = reminder.reminder_datetime - timedelta(minutes=reminder.notify_before)
            if notify_time <= now and reminder.reminder_datetime >= now:
                reminder.is_notified = True
                print(f"[Notification] یادآور: {reminder.title} - زمان: {reminder.reminder_datetime}")
        
        db.session.commit()
