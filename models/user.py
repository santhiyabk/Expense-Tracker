from utils.db import execute_query

class User:
    @staticmethod
    def get_by_email(email):
        """Fetch user by email address."""
        query = "SELECT * FROM users WHERE email = %s"
        user = execute_query(query, (email,), fetchone=True)
        if user:
            user['id'] = user['user_id']
        return user

    @staticmethod
    def get_by_id(user_id):
        """Fetch user by user_id."""
        query = "SELECT * FROM users WHERE user_id = %s"
        # We need to map 'user_id' key to 'id' if the routes use user['id']
        # Let's inspect routes/auth.py:
        # line 52: session['user_id'] = user['id']
        # line 169: success = User.update_password(user['id'], new_hash)
        # So we should ensure the dictionary returned has both 'id' and 'user_id' keys.
        user = execute_query(query, (user_id,), fetchone=True)
        if user:
            user['id'] = user['user_id']
        return user

    @staticmethod
    def create(full_name, email, password_hash, phone=None):
        """Create a new user and initialize their settings and default categories."""
        # 1. Insert user
        query_user = """
            INSERT INTO users (full_name, email, password_hash, phone, created_at, updated_at, is_active)
            VALUES (%s, %s, %s, %s, NOW(), NOW(), 1)
        """
        user_id = execute_query(query_user, (full_name, email, password_hash, phone), commit=True)
        if not user_id:
            return None

        # 2. Insert default settings
        query_settings = """
            INSERT INTO settings (user_id, currency, date_format, email_alerts, budget_alerts, theme, language)
            VALUES (%s, 'USD', '%%Y-%%m-%%d', 1, 1, 'light', 'en')
        """
        execute_query(query_settings, (user_id,), commit=True)

        # 3. Insert default categories for this user
        default_categories = [
            # Income Categories
            ('Salary', 'income', 'fas fa-briefcase', '#27ae60'),
            ('Freelance', 'income', 'fas fa-laptop', '#2ecc71'),
            ('Business', 'income', 'fas fa-chart-line', '#1abc9c'),
            ('Investment', 'income', 'fas fa-university', '#9b59b6'),
            ('Other Income', 'income', 'fas fa-coins', '#f1c40f'),
            # Expense Categories
            ('Food & Dining', 'expense', 'fas fa-utensils', '#e74c3c'),
            ('Transportation', 'expense', 'fas fa-car', '#3498db'),
            ('Shopping', 'expense', 'fas fa-shopping-bag', '#9b59b6'),
            ('Utilities', 'expense', 'fas fa-bolt', '#f1c40f'),
            ('Rent / Housing', 'expense', 'fas fa-home', '#e67e22'),
            ('Entertainment', 'expense', 'fas fa-film', '#34495e'),
            ('Healthcare', 'expense', 'fas fa-heartbeat', '#2ecc71'),
            ('Other Expense', 'expense', 'fas fa-credit-card', '#95a5a6')
        ]
        
        query_cat = """
            INSERT INTO categories (user_id, name, type, icon, color, created_at)
            VALUES (%s, %s, %s, %s, %s, NOW())
        """
        for name, type_val, icon, color in default_categories:
            execute_query(query_cat, (user_id, name, type_val, icon, color), commit=True)

        return user_id

    @staticmethod
    def update_profile(user_id, full_name, phone, currency):
        """Update user profile info."""
        query_user = """
            UPDATE users 
            SET full_name = %s, phone = %s, currency = %s, updated_at = NOW() 
            WHERE user_id = %s
        """
        user_updated = execute_query(query_user, (full_name, phone, currency, user_id), commit=True)
        
        # Also update the currency in settings table for consistency
        query_settings = "UPDATE settings SET currency = %s WHERE user_id = %s"
        execute_query(query_settings, (currency, user_id), commit=True)
        
        return user_updated is not None

    @staticmethod
    def update_password(user_id, password_hash):
        """Update user's password hash."""
        query = "UPDATE users SET password_hash = %s, updated_at = NOW() WHERE user_id = %s"
        result = execute_query(query, (password_hash, user_id), commit=True)
        return result is not None

    @staticmethod
    def update_photo(user_id, photo_url):
        """Update user's profile photo URL."""
        query = "UPDATE users SET profile_photo = %s, updated_at = NOW() WHERE user_id = %s"
        result = execute_query(query, (photo_url, user_id), commit=True)
        return result is not None

    @staticmethod
    def delete(user_id):
        """Permanently delete user account and all associated data."""
        # Due to FK constraints, we delete child tables first or let DB cascade if defined.
        # To be safe, we delete manually in order.
        tables = ['settings', 'budgets', 'expenses', 'income', 'categories']
        for table in tables:
            query = f"DELETE FROM {table} WHERE user_id = %s"
            execute_query(query, (user_id,), commit=True)
        
        query_user = "DELETE FROM users WHERE user_id = %s"
        result = execute_query(query_user, (user_id,), commit=True)
        return result is not None

    @staticmethod
    def get_settings(user_id):
        """Fetch user settings."""
        query = "SELECT * FROM settings WHERE user_id = %s"
        return execute_query(query, (user_id,), fetchone=True)

    @staticmethod
    def update_settings(user_id, settings_dict):
        """Update user settings."""
        query = """
            UPDATE settings 
            SET currency = %s, date_format = %s, email_alerts = %s, budget_alerts = %s, theme = %s, language = %s
            WHERE user_id = %s
        """
        params = (
            settings_dict.get('currency', 'USD'),
            settings_dict.get('date_format', '%Y-%m-%d'),
            1 if settings_dict.get('email_alerts') else 0,
            1 if settings_dict.get('budget_alerts') else 0,
            settings_dict.get('theme', 'light'),
            settings_dict.get('language', 'en'),
            user_id
        )
        result = execute_query(query, params, commit=True)
        
        # Keep currency on user model in sync
        query_user = "UPDATE users SET currency = %s WHERE user_id = %s"
        execute_query(query_user, (settings_dict.get('currency', 'USD'), user_id), commit=True)
        
        return result is not None
