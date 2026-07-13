import re
import html
from datetime import datetime


def validate_email(email):
    """
    Validate an email address format.

    Args:
        email (str): The email address to validate.

    Returns:
        bool: True if the email is valid, False otherwise.
    """
    if not email or not isinstance(email, str):
        return False

    email = email.strip()

    pattern = r'^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        return False

    if len(email) > 254:
        return False

    local_part, domain = email.rsplit('@', 1)
    if len(local_part) > 64:
        return False

    if '..' in email:
        return False

    return True


def validate_password(password):
    """
    Validate a password against security rules.

    Rules:
        - Minimum 8 characters
        - At least one uppercase letter
        - At least one lowercase letter
        - At least one digit
        - At least one special character

    Args:
        password (str): The password to validate.

    Returns:
        tuple: (bool, str) where bool indicates validity and str contains
               an error message if invalid, or empty string if valid.
    """
    if not password or not isinstance(password, str):
        return False, 'Password is required.'

    if len(password) < 8:
        return False, 'Password must be at least 8 characters long.'

    if len(password) > 128:
        return False, 'Password must not exceed 128 characters.'

    if not re.search(r'[A-Z]', password):
        return False, 'Password must contain at least one uppercase letter.'

    if not re.search(r'[a-z]', password):
        return False, 'Password must contain at least one lowercase letter.'

    if not re.search(r'\d', password):
        return False, 'Password must contain at least one number.'

    special_chars = r'[!@#$%^&*()_+\-=\[\]{};\':"\\|,.<>\/?`~]'
    if not re.search(special_chars, password):
        return False, 'Password must contain at least one special character (!@#$%^&* etc.).'

    return True, ''


def validate_amount(amount):
    """
    Validate that a value is a positive number suitable for financial transactions.

    Args:
        amount: The value to validate (str, int, or float).

    Returns:
        bool: True if the amount is a valid positive number, False otherwise.
    """
    if amount is None:
        return False

    try:
        value = float(amount)
        if value <= 0:
            return False
        if value > 999999999.99:
            return False
        str_amount = str(amount)
        if '.' in str_amount:
            decimal_part = str_amount.split('.')[1]
            if len(decimal_part) > 2:
                return False
        return True
    except (ValueError, TypeError):
        return False


def validate_date(date_string):
    """
    Validate a date string in YYYY-MM-DD format.

    Args:
        date_string (str): The date string to validate.

    Returns:
        bool: True if the date string is valid, False otherwise.
    """
    if not date_string or not isinstance(date_string, str):
        return False

    date_string = date_string.strip()

    pattern = r'^\d{4}-\d{2}-\d{2}$'
    if not re.match(pattern, date_string):
        return False

    try:
        parsed_date = datetime.strptime(date_string, '%Y-%m-%d')
        if parsed_date.year < 1900 or parsed_date.year > 2100:
            return False
        return True
    except ValueError:
        return False


def validate_required(value):
    """
    Validate that a value is not empty or None.

    Args:
        value: The value to check.

    Returns:
        bool: True if the value is non-empty, False otherwise.
    """
    if value is None:
        return False

    if isinstance(value, str):
        return len(value.strip()) > 0

    if isinstance(value, (int, float)):
        return True

    if isinstance(value, (list, dict)):
        return len(value) > 0

    return bool(value)


def sanitize_input(value):
    """
    Sanitize a string input by stripping whitespace and escaping HTML entities.

    Args:
        value: The value to sanitize.

    Returns:
        str: The sanitized string, or empty string if value is None.
    """
    if value is None:
        return ''

    if not isinstance(value, str):
        value = str(value)

    value = value.strip()
    value = html.escape(value, quote=True)

    return value


def validate_phone(phone):
    """
    Validate a phone number.

    Args:
        phone (str): The phone number to validate.

    Returns:
        bool: True if the phone number is valid, False otherwise.
    """
    if not phone or not isinstance(phone, str):
        return False

    cleaned = re.sub(r'[\s\-\(\)\+]', '', phone)

    if not cleaned.isdigit():
        return False

    return 7 <= len(cleaned) <= 15


def validate_month_year(month, year):
    """
    Validate month and year values.

    Args:
        month (int|str): Month number (1-12).
        year (int|str): Four-digit year.

    Returns:
        bool: True if month and year are valid, False otherwise.
    """
    try:
        month = int(month)
        year = int(year)
        return 1 <= month <= 12 and 1900 <= year <= 2100
    except (ValueError, TypeError):
        return False


def validate_file_extension(filename, allowed_extensions):
    """
    Validate a file extension against a set of allowed extensions.

    Args:
        filename (str): The filename to check.
        allowed_extensions (set): Set of allowed extensions (without dot).

    Returns:
        bool: True if the file extension is allowed, False otherwise.
    """
    if not filename or '.' not in filename:
        return False

    extension = filename.rsplit('.', 1)[1].lower()
    return extension in allowed_extensions
