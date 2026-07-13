from functools import wraps
from flask import session, redirect, url_for, flash
from utils.db import execute_query


def login_required(f):
    """
    Decorator that enforces authentication on a route.

    If the user is not logged in (no 'user_id' in session), they are
    redirected to the login page with an informational flash message.

    Usage:
        @app.route('/dashboard')
        @login_required
        def dashboard():
            ...
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


def get_current_user():
    """
    Retrieve the currently logged-in user's data from the database.

    Reads the user_id from Flask session and fetches the full user record
    including their settings (currency, theme, date_format).

    Returns:
        dict|None: A dictionary with user data, or None if not logged in
                   or user not found.
    """
    user_id = session.get('user_id')
    if not user_id:
        return None

    try:
        query = """
            SELECT
                u.user_id,
                u.full_name,
                u.email,
                u.phone,
                u.profile_photo,
                u.currency,
                u.created_at,
                u.updated_at,
                u.is_active,
                COALESCE(s.theme, 'light') AS theme,
                COALESCE(s.date_format, 'YYYY-MM-DD') AS date_format,
                COALESCE(s.language, 'en') AS language,
                COALESCE(s.email_alerts, 1) AS email_alerts,
                COALESCE(s.budget_alerts, 1) AS budget_alerts
            FROM users u
            LEFT JOIN settings s ON u.user_id = s.user_id
            WHERE u.user_id = %s AND u.is_active = 1
        """
        user = execute_query(query, (user_id,), fetchone=True)
        return user
    except RuntimeError:
        return None


def format_currency(amount, currency='USD'):
    """
    Format a numeric amount as a currency string.

    Supports common currency symbols. Falls back to the currency code prefix
    for unrecognised currencies.

    Args:
        amount (float|int|str): The numeric amount to format.
        currency (str): ISO 4217 currency code (e.g. 'USD', 'EUR', 'GBP').

    Returns:
        str: Formatted currency string (e.g. '$1,234.56', '€1,234.56').
    """
    currency_symbols = {
        'USD': '$',
        'EUR': '€',
        'GBP': '£',
        'INR': '₹',
        'JPY': '¥',
        'CAD': 'CA$',
        'AUD': 'A$',
        'CHF': 'CHF ',
        'CNY': '¥',
        'SGD': 'S$',
        'AED': 'AED ',
        'SAR': 'SAR ',
        'MYR': 'RM',
        'PHP': '₱',
        'IDR': 'Rp',
        'BRL': 'R$',
        'MXN': 'MX$',
        'ZAR': 'R',
        'NGN': '₦',
        'EGP': 'E£',
    }

    try:
        amount_float = float(amount)
    except (TypeError, ValueError):
        amount_float = 0.0

    symbol = currency_symbols.get(str(currency).upper(), f'{currency} ')

    if currency in ('JPY', 'IDR'):
        return f"{symbol}{int(amount_float):,}"

    return f"{symbol}{amount_float:,.2f}"


def get_month_name(month_number):
    """
    Convert a numeric month (1–12) to its full English name.

    Args:
        month_number (int|str): The month number (1 = January, 12 = December).

    Returns:
        str: The full month name, or 'Unknown' for out-of-range values.
    """
    months = {
        1: 'January',
        2: 'February',
        3: 'March',
        4: 'April',
        5: 'May',
        6: 'June',
        7: 'July',
        8: 'August',
        9: 'September',
        10: 'October',
        11: 'November',
        12: 'December'
    }
    try:
        return months.get(int(month_number), 'Unknown')
    except (TypeError, ValueError):
        return 'Unknown'


def calculate_percentage(part, total):
    """
    Calculate the percentage that `part` represents of `total`.

    Args:
        part (float|int): The partial value.
        total (float|int): The total value.

    Returns:
        float: The percentage (0.0 – 100.0), rounded to two decimal places.
               Returns 0.0 if total is zero to avoid division-by-zero errors.
    """
    try:
        part = float(part)
        total = float(total)
        if total == 0:
            return 0.0
        percentage = (part / total) * 100
        return round(percentage, 2)
    except (TypeError, ValueError, ZeroDivisionError):
        return 0.0


def paginate_query(query, params, page, per_page=10):
    """
    Add LIMIT/OFFSET to a SQL query for pagination.

    Args:
        query (str): The base SQL SELECT query (without LIMIT/OFFSET).
        params (tuple): Existing query parameters.
        page (int): The page number (1-indexed).
        per_page (int): Number of records per page.

    Returns:
        tuple: (paginated_query, extended_params) ready for execute_query().
    """
    if page < 1:
        page = 1
    offset = (page - 1) * per_page
    paginated_query = f"{query} LIMIT %s OFFSET %s"
    extended_params = tuple(params) + (per_page, offset)
    return paginated_query, extended_params


def get_pagination_info(total_records, page, per_page=10):
    """
    Compute pagination metadata.

    Args:
        total_records (int): Total number of records.
        page (int): Current page number (1-indexed).
        per_page (int): Number of records per page.

    Returns:
        dict: {
            'total': int,
            'per_page': int,
            'current_page': int,
            'total_pages': int,
            'has_prev': bool,
            'has_next': bool,
            'prev_page': int|None,
            'next_page': int|None,
        }
    """
    import math
    total_pages = math.ceil(total_records / per_page) if per_page > 0 else 1
    if page < 1:
        page = 1
    if page > total_pages:
        page = total_pages

    return {
        'total': total_records,
        'per_page': per_page,
        'current_page': page,
        'total_pages': total_pages,
        'has_prev': page > 1,
        'has_next': page < total_pages,
        'prev_page': page - 1 if page > 1 else None,
        'next_page': page + 1 if page < total_pages else None,
    }
