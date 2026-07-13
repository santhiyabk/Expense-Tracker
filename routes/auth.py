from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from models.user import User
import re

auth = Blueprint('auth', __name__, url_prefix='/auth')


def is_valid_email(email):
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(pattern, email) is not None


def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


@auth.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('dashboard.dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()

        if not email or not password:
            flash('Email and password are required.', 'danger')
            return render_template('auth/login.html', email=email)

        if not is_valid_email(email):
            flash('Please enter a valid email address.', 'danger')
            return render_template('auth/login.html', email=email)

        user = User.get_by_email(email)
        if not user:
            flash('No account found with that email address.', 'danger')
            return render_template('auth/login.html', email=email)

        if not check_password_hash(user['password_hash'], password):
            flash('Incorrect password. Please try again.', 'danger')
            return render_template('auth/login.html', email=email)

        session.clear()
        session['user_id'] = user['id']
        session['user_name'] = user['full_name']
        session['user_email'] = user['email']
        session['user_photo'] = user.get('profile_photo', '')
        session.permanent = True

        flash(f"Welcome back, {user['full_name']}!", 'success')
        next_page = request.args.get('next')
        if next_page:
            return redirect(next_page)
        return redirect(url_for('dashboard.dashboard'))

    return render_template('auth/login.html')


@auth.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('dashboard.dashboard'))

    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        confirm_password = request.form.get('confirm_password', '').strip()
        phone = request.form.get('phone', '').strip()

        errors = []

        if not full_name:
            errors.append('Full name is required.')
        elif len(full_name) < 2:
            errors.append('Full name must be at least 2 characters.')

        if not email:
            errors.append('Email address is required.')
        elif not is_valid_email(email):
            errors.append('Please enter a valid email address.')

        if not password:
            errors.append('Password is required.')
        elif len(password) < 8:
            errors.append('Password must be at least 8 characters long.')

        if password != confirm_password:
            errors.append('Passwords do not match.')

        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('auth/register.html',
                                   full_name=full_name, email=email, phone=phone)

        existing_user = User.get_by_email(email)
        if existing_user:
            flash('An account with this email already exists. Please log in.', 'danger')
            return render_template('auth/register.html',
                                   full_name=full_name, email=email, phone=phone)

        password_hash = generate_password_hash(password)
        user_id = User.create(full_name, email, password_hash, phone)

        if user_id:
            flash('Account created successfully! Please log in.', 'success')
            return redirect(url_for('auth.login'))
        else:
            flash('Registration failed. Please try again.', 'danger')
            return render_template('auth/register.html',
                                   full_name=full_name, email=email, phone=phone)

    return render_template('auth/register.html')


@auth.route('/logout')
def logout():
    user_name = session.get('user_name', 'User')
    session.clear()
    flash(f'You have been logged out, {user_name}. See you soon!', 'info')
    return redirect(url_for('auth.login'))


@auth.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if 'user_id' in session:
        return redirect(url_for('dashboard.dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        new_password = request.form.get('new_password', '').strip()
        confirm_password = request.form.get('confirm_password', '').strip()

        if not email:
            flash('Email address is required.', 'danger')
            return render_template('auth/forgot_password.html')

        if not is_valid_email(email):
            flash('Please enter a valid email address.', 'danger')
            return render_template('auth/forgot_password.html', email=email)

        user = User.get_by_email(email)
        if not user:
            flash('No account found with that email address.', 'danger')
            return render_template('auth/forgot_password.html', email=email)

        if not new_password:
            flash('New password is required.', 'danger')
            return render_template('auth/forgot_password.html', email=email)

        if len(new_password) < 8:
            flash('Password must be at least 8 characters long.', 'danger')
            return render_template('auth/forgot_password.html', email=email)

        if new_password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('auth/forgot_password.html', email=email)

        new_hash = generate_password_hash(new_password)
        success = User.update_password(user['id'], new_hash)

        if success:
            flash('Password updated successfully! Please log in with your new password.', 'success')
            return redirect(url_for('auth.login'))
        else:
            flash('Password reset failed. Please try again.', 'danger')
            return render_template('auth/forgot_password.html', email=email)

    return render_template('auth/forgot_password.html')


@auth.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    user_id = session.get('user_id')

    if request.method == 'POST':
        current_password = request.form.get('current_password', '').strip()
        new_password = request.form.get('new_password', '').strip()
        confirm_password = request.form.get('confirm_password', '').strip()

        if not current_password or not new_password or not confirm_password:
            flash('All fields are required.', 'danger')
            return render_template('auth/change_password.html')

        user = User.get_by_id(user_id)
        if not user:
            flash('User not found. Please log in again.', 'danger')
            return redirect(url_for('auth.login'))

        if not check_password_hash(user['password_hash'], current_password):
            flash('Current password is incorrect.', 'danger')
            return render_template('auth/change_password.html')

        if len(new_password) < 8:
            flash('New password must be at least 8 characters long.', 'danger')
            return render_template('auth/change_password.html')

        if new_password != confirm_password:
            flash('New passwords do not match.', 'danger')
            return render_template('auth/change_password.html')

        if check_password_hash(user['password_hash'], new_password):
            flash('New password must be different from the current password.', 'danger')
            return render_template('auth/change_password.html')

        new_hash = generate_password_hash(new_password)
        success = User.update_password(user_id, new_hash)

        if success:
            flash('Password changed successfully!', 'success')
            return redirect(url_for('profile.profile'))
        else:
            flash('Password change failed. Please try again.', 'danger')
            return render_template('auth/change_password.html')

    return render_template('auth/change_password.html')
