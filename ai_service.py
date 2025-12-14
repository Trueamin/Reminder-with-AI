from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from models import db, Topic, Reminder, AISuggestion
from datetime import datetime, timedelta
import os

ai_bp = Blueprint('ai', __name__, url_prefix='/ai')

def get_openai_client():
    try:
        from openai import OpenAI
        api_key = os.environ.get('OPENAI_API_KEY')
        if api_key:
            return OpenAI(api_key=api_key)
    except Exception as e:
        print(f"OpenAI client error: {e}")
    return None

def analyze_reminders_with_ai(user_id):
    topics = Topic.query.filter_by(user_id=user_id).all()
    reminders = Reminder.query.join(Topic).filter(Topic.user_id == user_id).all()
    
    if not reminders:
        return []
    
    client = get_openai_client()
    suggestions = []
    
    if client:
        try:
            reminder_data = []
            for r in reminders:
                reminder_data.append({
                    'title': r.title,
                    'topic': r.topic.name,
                    'datetime': r.reminder_datetime.strftime('%Y-%m-%d %H:%M'),
                    'description': r.description or '',
                    'is_completed': r.is_completed
                })
            
            topic_names = [t.name for t in topics]
            
            prompt = f"""شما یک دستیار هوشمند برای مدیریت یادآورها هستید. لطفاً یادآورهای کاربر را تحلیل کنید و پیشنهادات مفیدی ارائه دهید.

موضوعات کاربر: {', '.join(topic_names)}

یادآورهای فعلی:
{str(reminder_data)}

لطفاً حداکثر ۳ پیشنهاد به زبان فارسی ارائه دهید. پیشنهادات می‌توانند شامل موارد زیر باشند:
۱. زمان‌های بهتر برای یادآورها
۲. یادآورهای تکراری برای عادت‌سازی (مثلاً مصرف دارو)
۳. یادآورهای از دست رفته بر اساس الگوی رفتاری کاربر

پاسخ را به صورت JSON با فرمت زیر برگردانید:
[
  {{
    "type": "نوع پیشنهاد (زمان_بهتر/تکراری/پیشنهاد_جدید)",
    "title": "عنوان کوتاه پیشنهاد",
    "description": "توضیحات کامل پیشنهاد",
    "action": "اقدام پیشنهادی"
  }}
]"""

            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": "شما یک دستیار هوشمند فارسی‌زبان هستید که در مدیریت یادآورها تخصص دارید."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                max_tokens=1000
            )
            
            import json
            result = json.loads(response.choices[0].message.content)
            
            if isinstance(result, dict) and 'suggestions' in result:
                suggestions = result['suggestions']
            elif isinstance(result, list):
                suggestions = result
            else:
                suggestions = [result]
                
        except Exception as e:
            print(f"AI analysis error: {e}")
            suggestions = generate_rule_based_suggestions(reminders, topics)
    else:
        suggestions = generate_rule_based_suggestions(reminders, topics)
    
    return suggestions

def generate_rule_based_suggestions(reminders, topics):
    suggestions = []
    
    topic_counts = {}
    for r in reminders:
        topic_name = r.topic.name
        topic_counts[topic_name] = topic_counts.get(topic_name, 0) + 1
    
    medicine_topics = ['دارو', 'پزشکی', 'سلامت', 'medicine', 'health']
    study_topics = ['درس', 'مطالعه', 'امتحان', 'study', 'exam']
    
    for topic in topics:
        if any(med in topic.name.lower() for med in medicine_topics):
            topic_reminders = [r for r in reminders if r.topic_id == topic.id]
            if len(topic_reminders) < 3:
                suggestions.append({
                    'type': 'تکراری',
                    'title': 'یادآور دارویی تکراری',
                    'description': f'برای موضوع "{topic.name}"، پیشنهاد می‌شود یادآورهای روزانه برای مصرف منظم دارو تنظیم کنید.',
                    'action': 'ایجاد یادآور تکراری روزانه'
                })
        
        if any(study in topic.name.lower() for study in study_topics):
            suggestions.append({
                'type': 'پیشنهاد_جدید',
                'title': 'یادآور مرور قبل از امتحان',
                'description': f'برای موضوع "{topic.name}"، پیشنهاد می‌شود یک یادآور برای مرور مطالب یک روز قبل از امتحان تنظیم کنید.',
                'action': 'ایجاد یادآور مرور'
            })
    
    morning_reminders = [r for r in reminders if r.reminder_datetime.hour < 9]
    evening_reminders = [r for r in reminders if r.reminder_datetime.hour > 20]
    
    if len(morning_reminders) > 3:
        suggestions.append({
            'type': 'زمان_بهتر',
            'title': 'پراکندگی یادآورهای صبحگاهی',
            'description': 'تعداد زیادی یادآور در ساعات اولیه صبح دارید. پیشنهاد می‌شود برخی را به ساعات دیگر منتقل کنید.',
            'action': 'بازتنظیم زمان یادآورها'
        })
    
    return suggestions[:3]

@ai_bp.route('/suggestions')
@login_required
def get_suggestions():
    suggestions = AISuggestion.query.filter_by(
        user_id=current_user.id,
        status='pending'
    ).order_by(AISuggestion.created_at.desc()).all()
    return render_template('ai/suggestions.html', suggestions=suggestions)

@ai_bp.route('/analyze', methods=['POST'])
@login_required
def analyze():
    AISuggestion.query.filter_by(user_id=current_user.id, status='pending').delete()
    
    suggestions = analyze_reminders_with_ai(current_user.id)
    
    for s in suggestions:
        suggestion = AISuggestion(
            suggestion_type=s.get('type', 'پیشنهاد'),
            title=s.get('title', 'پیشنهاد هوش مصنوعی'),
            description=s.get('description', ''),
            suggested_action=s.get('action', ''),
            user_id=current_user.id,
            status='pending'
        )
        db.session.add(suggestion)
    
    db.session.commit()
    
    flash(f'{len(suggestions)} پیشنهاد جدید از هوش مصنوعی دریافت شد.', 'success')
    return redirect(url_for('ai.get_suggestions'))

@ai_bp.route('/suggestion/<int:suggestion_id>/accept', methods=['POST'])
@login_required
def accept_suggestion(suggestion_id):
    suggestion = AISuggestion.query.filter_by(
        id=suggestion_id,
        user_id=current_user.id
    ).first_or_404()
    
    suggestion.status = 'accepted'
    db.session.commit()
    
    flash('پیشنهاد پذیرفته شد.', 'success')
    return redirect(url_for('ai.get_suggestions'))

@ai_bp.route('/suggestion/<int:suggestion_id>/reject', methods=['POST'])
@login_required
def reject_suggestion(suggestion_id):
    suggestion = AISuggestion.query.filter_by(
        id=suggestion_id,
        user_id=current_user.id
    ).first_or_404()
    
    suggestion.status = 'rejected'
    db.session.commit()
    
    flash('پیشنهاد رد شد.', 'info')
    return redirect(url_for('ai.get_suggestions'))
