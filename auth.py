from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User
import re

auth_bp = Blueprint('auth', __name__)

def validate_phone(phone):
    pattern = r'^\+98[0-9]{10}$'
    return re.match(pattern, phone) is not None

def validate_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        email = request.form.get('email', '').strip().lower()
        phone = request.form.get('phone', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        errors = []
        
        if not full_name or len(full_name) < 2:
            errors.append('نام کامل باید حداقل ۲ کاراکتر باشد.')
        
        if not validate_email(email):
            errors.append('ایمیل وارد شده معتبر نیست.')
        
        if not validate_phone(phone):
            errors.append('شماره تلفن باید با +98 شروع شود و ۱۰ رقم بعد از آن داشته باشد.')
        
        if len(password) < 6:
            errors.append('رمز عبور باید حداقل ۶ کاراکتر باشد.')
        
        if password != confirm_password:
            errors.append('رمز عبور و تکرار آن یکسان نیستند.')
        
        if User.query.filter_by(email=email).first():
            errors.append('این ایمیل قبلاً ثبت شده است.')
        
        if User.query.filter_by(phone=phone).first():
            errors.append('این شماره تلفن قبلاً ثبت شده است.')
        
        if errors:
            for error in errors:
                flash(error, 'error')
            return render_template('register.html', 
                                 full_name=full_name, 
                                 email=email, 
                                 phone=phone)
        
        user = User(full_name=full_name, email=email, phone=phone)
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        flash('ثبت‌نام با موفقیت انجام شد. لطفاً وارد شوید.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        identifier = request.form.get('identifier', '').strip()
        password = request.form.get('password', '')
        remember = request.form.get('remember', False)
        
        user = None
        if '@' in identifier:
            user = User.query.filter_by(email=identifier.lower()).first()
        else:
            user = User.query.filter_by(phone=identifier).first()
        
        if user and user.check_password(password):
            login_user(user, remember=bool(remember))
            next_page = request.args.get('next')
            flash('خوش آمدید!', 'success')
            return redirect(next_page or url_for('dashboard'))
        else:
            flash('ایمیل/شماره تلفن یا رمز عبور اشتباه است.', 'error')
    
    return render_template('login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('با موفقیت خارج شدید.', 'success')
    return redirect(url_for('index'))
