from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from functools import wraps
from models.user import User

settings_bp = Blueprint('settings', __name__, url_prefix='/settings')

VALID_CURRENCIES = ['USD', 'EUR', 'GBP', 'INR', 'JPY', 'CAD', 'AUD', 'CHF', 'CNY', 'SGD', 'BRL', 'MXN', 'ZAR', 'AED']
VALID_DATE_FORMATS = ['%Y-%m-%d', '%d/%m/%Y', '%m/%d/%Y', '%d-%m-%Y', '%B %d, %Y']
VALID_LANGUAGES = ['en', 'es', 'fr', 'de', 'pt', 'zh', 'hi', 'ar', 'ja', 'ru']
VALID_THEMES = ['light', 'dark', 'system']


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


@settings_bp.route('/', methods=['GET', 'POST'])
@login_required
def settings():
    user_id = session.get('user_id')

    try:
        current_settings = User.get_settings(user_id)
    except Exception as e:
        flash(f'Error fetching settings: {str(e)}', 'danger')
        current_settings = {}

    if not current_settings:
        current_settings = {
            'currency': 'USD',
            'date_format': '%Y-%m-%d',
            'email_alerts': True,
            'budget_alerts': True,
            'theme': 'light',
            'language': 'en'
        }

    if request.method == 'POST':
        currency = request.form.get('currency', 'USD').strip()
        date_format = request.form.get('date_format', '%Y-%m-%d').strip()
        email_alerts = request.form.get('email_alerts') == 'on'
        budget_alerts = request.form.get('budget_alerts') == 'on'
        theme = request.form.get('theme', 'light').strip()
        language = request.form.get('language', 'en').strip()

        errors = []

        if currency not in VALID_CURRENCIES:
            errors.append(f'Invalid currency selected. Please choose from: {", ".join(VALID_CURRENCIES)}')

        if date_format not in VALID_DATE_FORMATS:
            errors.append('Invalid date format selected.')

        if theme not in VALID_THEMES:
            errors.append('Invalid theme selected. Choose light, dark, or system.')

        if language not in VALID_LANGUAGES:
            errors.append('Invalid language selected.')

        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template(
                'settings/settings.html',
                settings=current_settings,
                valid_currencies=VALID_CURRENCIES,
                valid_date_formats=VALID_DATE_FORMATS,
                valid_themes=VALID_THEMES,
                valid_languages=VALID_LANGUAGES
            )

        new_settings = {
            'currency': currency,
            'date_format': date_format,
            'email_alerts': email_alerts,
            'budget_alerts': budget_alerts,
            'theme': theme,
            'language': language
        }

        try:
            success = User.update_settings(user_id, new_settings)
            if success:
                session['user_settings'] = new_settings
                flash('Settings saved successfully!', 'success')
                return redirect(url_for('settings.settings'))
            else:
                flash('Failed to save settings. Please try again.', 'danger')
        except Exception as e:
            flash(f'Error saving settings: {str(e)}', 'danger')

        return render_template(
            'settings/settings.html',
            settings=new_settings,
            valid_currencies=VALID_CURRENCIES,
            valid_date_formats=VALID_DATE_FORMATS,
            valid_themes=VALID_THEMES,
            valid_languages=VALID_LANGUAGES
        )

    return render_template(
        'settings/settings.html',
        settings=current_settings,
        valid_currencies=VALID_CURRENCIES,
        valid_date_formats=VALID_DATE_FORMATS,
        valid_themes=VALID_THEMES,
        valid_languages=VALID_LANGUAGES
    )
