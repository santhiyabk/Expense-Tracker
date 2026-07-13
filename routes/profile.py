from flask import Blueprint, render_template, request, redirect, url_for, session, flash, current_app
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
from models.user import User
import os
import uuid

profile_bp = Blueprint('profile', __name__, url_prefix='/profile')

ALLOWED_PHOTO_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


def allowed_photo(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_PHOTO_EXTENSIONS


@profile_bp.route('/', methods=['GET', 'POST'])
@login_required
def profile():
    user_id = session.get('user_id')

    try:
        user = User.get_by_id(user_id)
    except Exception as e:
        flash(f'Error fetching profile: {str(e)}', 'danger')
        return redirect(url_for('dashboard.dashboard'))

    if not user:
        flash('User not found. Please log in again.', 'danger')
        session.clear()
        return redirect(url_for('auth.login'))

    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        phone = request.form.get('phone', '').strip()
        currency = request.form.get('currency', 'USD').strip()

        errors = []

        if not full_name:
            errors.append('Full name is required.')
        elif len(full_name) < 2:
            errors.append('Full name must be at least 2 characters.')
        elif len(full_name) > 150:
            errors.append('Full name must not exceed 150 characters.')

        valid_currencies = ['USD', 'EUR', 'GBP', 'INR', 'JPY', 'CAD', 'AUD', 'CHF', 'CNY', 'SGD']
        if currency not in valid_currencies:
            currency = 'USD'

        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('profile/profile.html', user=user, form_data=request.form)

        try:
            success = User.update_profile(user_id, full_name, phone, currency)
            if success:
                session['user_name'] = full_name
                flash('Profile updated successfully!', 'success')
                return redirect(url_for('profile.profile'))
            else:
                flash('Failed to update profile. Please try again.', 'danger')
        except Exception as e:
            flash(f'Error updating profile: {str(e)}', 'danger')

        return render_template('profile/profile.html', user=user, form_data=request.form)

    return render_template('profile/profile.html', user=user, form_data=user)


@profile_bp.route('/upload-photo', methods=['POST'])
@login_required
def upload_photo():
    user_id = session.get('user_id')

    if 'photo' not in request.files:
        flash('No photo file provided.', 'danger')
        return redirect(url_for('profile.profile'))

    file = request.files['photo']

    if file.filename == '':
        flash('No photo selected.', 'danger')
        return redirect(url_for('profile.profile'))

    if not allowed_photo(file.filename):
        flash('Invalid file type. Allowed: PNG, JPG, JPEG, GIF, WEBP.', 'danger')
        return redirect(url_for('profile.profile'))

    file.seek(0, os.SEEK_END)
    file_size = file.tell()
    file.seek(0)
    if file_size > 5 * 1024 * 1024:
        flash('File size must not exceed 5MB.', 'danger')
        return redirect(url_for('profile.profile'))

    try:
        upload_folder = os.path.join(current_app.root_path, 'static', 'uploads', 'profiles')
        os.makedirs(upload_folder, exist_ok=True)

        try:
            existing_user = User.get_by_id(user_id)
            if existing_user and existing_user.get('profile_photo'):
                old_path = os.path.join(current_app.root_path, 'static', existing_user['profile_photo'])
                if os.path.exists(old_path):
                    os.remove(old_path)
        except Exception:
            pass

        ext = file.filename.rsplit('.', 1)[1].lower()
        unique_filename = f"profile_{user_id}_{uuid.uuid4().hex}.{ext}"
        file_path = os.path.join(upload_folder, unique_filename)
        file.save(file_path)

        relative_path = f"uploads/profiles/{unique_filename}"
        success = User.update_photo(user_id, relative_path)

        if success:
            session['user_photo'] = relative_path
            flash('Profile photo updated successfully!', 'success')
        else:
            flash('Photo saved but database update failed.', 'warning')
    except Exception as e:
        flash(f'Error uploading photo: {str(e)}', 'danger')

    return redirect(url_for('profile.profile'))


@profile_bp.route('/change-password', methods=['POST'])
@login_required
def change_password():
    user_id = session.get('user_id')

    current_password = request.form.get('current_password', '').strip()
    new_password = request.form.get('new_password', '').strip()
    confirm_password = request.form.get('confirm_password', '').strip()

    errors = []

    if not current_password:
        errors.append('Current password is required.')
    if not new_password:
        errors.append('New password is required.')
    elif len(new_password) < 8:
        errors.append('New password must be at least 8 characters long.')
    if not confirm_password:
        errors.append('Please confirm the new password.')
    elif new_password != confirm_password:
        errors.append('New passwords do not match.')

    if errors:
        for error in errors:
            flash(error, 'danger')
        return redirect(url_for('profile.profile'))

    try:
        user = User.get_by_id(user_id)
        if not user:
            flash('User not found. Please log in again.', 'danger')
            session.clear()
            return redirect(url_for('auth.login'))

        if not check_password_hash(user['password_hash'], current_password):
            flash('Current password is incorrect.', 'danger')
            return redirect(url_for('profile.profile'))

        if check_password_hash(user['password_hash'], new_password):
            flash('New password must be different from the current password.', 'danger')
            return redirect(url_for('profile.profile'))

        new_hash = generate_password_hash(new_password)
        success = User.update_password(user_id, new_hash)

        if success:
            flash('Password changed successfully!', 'success')
        else:
            flash('Failed to change password. Please try again.', 'danger')
    except Exception as e:
        flash(f'Error changing password: {str(e)}', 'danger')

    return redirect(url_for('profile.profile'))


@profile_bp.route('/delete-account', methods=['POST'])
@login_required
def delete_account():
    user_id = session.get('user_id')

    confirm = request.form.get('confirm_delete', '').strip()
    password = request.form.get('password', '').strip()

    if confirm != 'DELETE':
        flash('Please type "DELETE" to confirm account deletion.', 'danger')
        return redirect(url_for('profile.profile'))

    if not password:
        flash('Password is required to delete your account.', 'danger')
        return redirect(url_for('profile.profile'))

    try:
        user = User.get_by_id(user_id)
        if not user:
            flash('User not found.', 'danger')
            session.clear()
            return redirect(url_for('auth.login'))

        if not check_password_hash(user['password_hash'], password):
            flash('Incorrect password. Account deletion cancelled.', 'danger')
            return redirect(url_for('profile.profile'))

        if user.get('profile_photo'):
            try:
                photo_path = os.path.join(current_app.root_path, 'static', user['profile_photo'])
                if os.path.exists(photo_path):
                    os.remove(photo_path)
            except Exception:
                pass

        success = User.delete(user_id)

        if success:
            session.clear()
            flash('Your account and all associated data have been permanently deleted.', 'info')
            return redirect(url_for('auth.login'))
        else:
            flash('Failed to delete account. Please try again or contact support.', 'danger')
    except Exception as e:
        flash(f'Error deleting account: {str(e)}', 'danger')

    return redirect(url_for('profile.profile'))
