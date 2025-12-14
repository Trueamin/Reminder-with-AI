from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from models import db, Topic, Reminder
from datetime import datetime

reminders_bp = Blueprint('reminders', __name__, url_prefix='/reminders')

@reminders_bp.route('/')
@login_required
def list_reminders():
    reminders = Reminder.query.join(Topic).filter(
        Topic.user_id == current_user.id
    ).order_by(Reminder.reminder_datetime.asc()).all()
    return render_template('reminders/list.html', reminders=reminders)

@reminders_bp.route('/create', methods=['GET', 'POST'])
@reminders_bp.route('/create/<int:topic_id>', methods=['GET', 'POST'])
@login_required
def create_reminder(topic_id=None):
    topics = Topic.query.filter_by(user_id=current_user.id).all()
    
    if not topics:
        flash('ابتدا باید یک موضوع ایجاد کنید.', 'warning')
        return redirect(url_for('topics.create_topic'))
    
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        selected_topic_id = request.form.get('topic_id', type=int)
        date_str = request.form.get('date', '')
        time_str = request.form.get('time', '')
        notify_before = request.form.get('notify_before', 10, type=int)
        
        errors = []
        
        if not title:
            errors.append('عنوان یادآور الزامی است.')
        
        topic = Topic.query.filter_by(id=selected_topic_id, user_id=current_user.id).first()
        if not topic:
            errors.append('موضوع انتخاب شده معتبر نیست.')
        
        try:
            reminder_datetime = datetime.strptime(f'{date_str} {time_str}', '%Y-%m-%d %H:%M')
            if reminder_datetime < datetime.now():
                errors.append('تاریخ و زمان یادآور نمی‌تواند در گذشته باشد.')
        except ValueError:
            errors.append('تاریخ و زمان وارد شده معتبر نیست.')
            reminder_datetime = None
        
        if errors:
            for error in errors:
                flash(error, 'error')
            return render_template('reminders/create.html', topics=topics, selected_topic_id=topic_id)
        
        reminder = Reminder(
            title=title,
            description=description,
            reminder_datetime=reminder_datetime,
            notify_before=notify_before,
            topic_id=selected_topic_id
        )
        
        db.session.add(reminder)
        db.session.commit()
        
        flash('یادآور با موفقیت ایجاد شد.', 'success')
        return redirect(url_for('topics.view_topic', topic_id=selected_topic_id))
    
    return render_template('reminders/create.html', topics=topics, selected_topic_id=topic_id)

@reminders_bp.route('/<int:reminder_id>')
@login_required
def view_reminder(reminder_id):
    reminder = Reminder.query.join(Topic).filter(
        Reminder.id == reminder_id,
        Topic.user_id == current_user.id
    ).first_or_404()
    return render_template('reminders/view.html', reminder=reminder)

@reminders_bp.route('/<int:reminder_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_reminder(reminder_id):
    reminder = Reminder.query.join(Topic).filter(
        Reminder.id == reminder_id,
        Topic.user_id == current_user.id
    ).first_or_404()
    topics = Topic.query.filter_by(user_id=current_user.id).all()
    
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        selected_topic_id = request.form.get('topic_id', type=int)
        date_str = request.form.get('date', '')
        time_str = request.form.get('time', '')
        notify_before = request.form.get('notify_before', 10, type=int)
        
        errors = []
        
        if not title:
            errors.append('عنوان یادآور الزامی است.')
        
        topic = Topic.query.filter_by(id=selected_topic_id, user_id=current_user.id).first()
        if not topic:
            errors.append('موضوع انتخاب شده معتبر نیست.')
        
        try:
            reminder_datetime = datetime.strptime(f'{date_str} {time_str}', '%Y-%m-%d %H:%M')
        except ValueError:
            errors.append('تاریخ و زمان وارد شده معتبر نیست.')
            reminder_datetime = None
        
        if errors:
            for error in errors:
                flash(error, 'error')
            return render_template('reminders/edit.html', reminder=reminder, topics=topics)
        
        reminder.title = title
        reminder.description = description
        reminder.reminder_datetime = reminder_datetime
        reminder.notify_before = notify_before
        reminder.topic_id = selected_topic_id
        reminder.is_notified = False
        
        db.session.commit()
        
        flash('یادآور با موفقیت ویرایش شد.', 'success')
        return redirect(url_for('reminders.view_reminder', reminder_id=reminder_id))
    
    return render_template('reminders/edit.html', reminder=reminder, topics=topics)

@reminders_bp.route('/<int:reminder_id>/delete', methods=['POST'])
@login_required
def delete_reminder(reminder_id):
    reminder = Reminder.query.join(Topic).filter(
        Reminder.id == reminder_id,
        Topic.user_id == current_user.id
    ).first_or_404()
    
    topic_id = reminder.topic_id
    db.session.delete(reminder)
    db.session.commit()
    
    flash('یادآور با موفقیت حذف شد.', 'success')
    return redirect(url_for('topics.view_topic', topic_id=topic_id))

@reminders_bp.route('/<int:reminder_id>/complete', methods=['POST'])
@login_required
def complete_reminder(reminder_id):
    reminder = Reminder.query.join(Topic).filter(
        Reminder.id == reminder_id,
        Topic.user_id == current_user.id
    ).first_or_404()
    
    reminder.is_completed = not reminder.is_completed
    db.session.commit()
    
    status = 'تکمیل شده' if reminder.is_completed else 'در انتظار'
    flash(f'وضعیت یادآور به "{status}" تغییر یافت.', 'success')
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({'status': 'success', 'is_completed': reminder.is_completed})
    
    return redirect(request.referrer or url_for('dashboard'))
