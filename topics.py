from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from models import db, Topic, Reminder

topics_bp = Blueprint('topics', __name__, url_prefix='/topics')

@topics_bp.route('/')
@login_required
def list_topics():
    topics = Topic.query.filter_by(user_id=current_user.id).order_by(Topic.created_at.desc()).all()
    return render_template('topics/list.html', topics=topics)

@topics_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create_topic():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        color = request.form.get('color', '#3498db')
        icon = request.form.get('icon', '📌')
        
        if not name:
            flash('نام موضوع الزامی است.', 'error')
            return render_template('topics/create.html')
        
        if Topic.query.filter_by(user_id=current_user.id, name=name).first():
            flash('موضوعی با این نام قبلاً وجود دارد.', 'error')
            return render_template('topics/create.html')
        
        topic = Topic(
            name=name,
            description=description,
            color=color,
            icon=icon,
            user_id=current_user.id
        )
        
        db.session.add(topic)
        db.session.commit()
        
        flash('موضوع با موفقیت ایجاد شد.', 'success')
        return redirect(url_for('topics.list_topics'))
    
    return render_template('topics/create.html')

@topics_bp.route('/<int:topic_id>')
@login_required
def view_topic(topic_id):
    topic = Topic.query.filter_by(id=topic_id, user_id=current_user.id).first_or_404()
    reminders = Reminder.query.filter_by(topic_id=topic_id).order_by(Reminder.reminder_datetime.asc()).all()
    return render_template('topics/view.html', topic=topic, reminders=reminders)

@topics_bp.route('/<int:topic_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_topic(topic_id):
    topic = Topic.query.filter_by(id=topic_id, user_id=current_user.id).first_or_404()
    
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        color = request.form.get('color', '#3498db')
        icon = request.form.get('icon', '📌')
        
        if not name:
            flash('نام موضوع الزامی است.', 'error')
            return render_template('topics/edit.html', topic=topic)
        
        existing = Topic.query.filter_by(user_id=current_user.id, name=name).first()
        if existing and existing.id != topic_id:
            flash('موضوعی با این نام قبلاً وجود دارد.', 'error')
            return render_template('topics/edit.html', topic=topic)
        
        topic.name = name
        topic.description = description
        topic.color = color
        topic.icon = icon
        
        db.session.commit()
        
        flash('موضوع با موفقیت ویرایش شد.', 'success')
        return redirect(url_for('topics.view_topic', topic_id=topic_id))
    
    return render_template('topics/edit.html', topic=topic)

@topics_bp.route('/<int:topic_id>/delete', methods=['POST'])
@login_required
def delete_topic(topic_id):
    topic = Topic.query.filter_by(id=topic_id, user_id=current_user.id).first_or_404()
    
    db.session.delete(topic)
    db.session.commit()
    
    flash('موضوع با موفقیت حذف شد.', 'success')
    return redirect(url_for('topics.list_topics'))
