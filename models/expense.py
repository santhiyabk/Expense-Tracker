from utils.db import execute_query
from decimal import Decimal

class Expense:
    @staticmethod
    def create(user_id, category_id, description, amount, payment_mode, expense_date, notes=""):
        """Create a new expense record."""
        query = """
            INSERT INTO expenses (user_id, category_id, description, amount, payment_mode, expense_date, notes, created_at, updated_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
        """
        return execute_query(query, (user_id, category_id, description, amount, payment_mode, expense_date, notes), commit=True)

    @staticmethod
    def get_all(user_id, filters=None):
        """
        Get all expense records for a user with optional filters.
        Joins with categories to get category name, icon, and color.
        """
        if filters is None:
            filters = {}

        query = """
            SELECT e.*, c.name as category_name, c.icon as category_icon, c.color as category_color 
            FROM expenses e
            LEFT JOIN categories c ON e.category_id = c.category_id
            WHERE e.user_id = %s
        """
        params = [user_id]

        if 'category_id' in filters and filters['category_id']:
            query += " AND e.category_id = %s"
            params.append(filters['category_id'])

        if 'date_from' in filters and filters['date_from']:
            query += " AND e.expense_date >= %s"
            params.append(filters['date_from'])

        if 'date_to' in filters and filters['date_to']:
            query += " AND e.expense_date <= %s"
            params.append(filters['date_to'])

        if 'payment_mode' in filters and filters['payment_mode']:
            query += " AND e.payment_mode = %s"
            params.append(filters['payment_mode'])

        if 'search' in filters and filters['search']:
            query += " AND (e.description LIKE %s OR e.notes LIKE %s)"
            search_term = f"%{filters['search']}%"
            params.append(search_term)
            params.append(search_term)

        if 'month' in filters and filters['month']:
            query += " AND MONTH(e.expense_date) = %s"
            params.append(filters['month'])

        if 'year' in filters and filters['year']:
            query += " AND YEAR(e.expense_date) = %s"
            params.append(filters['year'])

        # Ordering & limits
        order_by = filters.get('order', 'e.expense_date DESC, e.expense_id DESC')
        query += f" ORDER BY {order_by}"

        if 'limit' in filters and filters['limit']:
            query += " LIMIT %s"
            params.append(int(filters['limit']))

        results = execute_query(query, tuple(params), fetchall=True)
        
        # Inject 'id' mapping for UI/routes
        for row in results:
            row['id'] = row['expense_id']
            if isinstance(row.get('amount'), Decimal):
                row['amount'] = float(row['amount'])
        
        return results

    @staticmethod
    def get_by_id(expense_id, user_id):
        """Fetch a specific expense record."""
        query = """
            SELECT e.*, c.name as category_name, c.icon as category_icon, c.color as category_color 
            FROM expenses e
            LEFT JOIN categories c ON e.category_id = c.category_id
            WHERE e.expense_id = %s AND e.user_id = %s
        """
        row = execute_query(query, (expense_id, user_id), fetchone=True)
        if row:
            row['id'] = row['expense_id']
            if isinstance(row.get('amount'), Decimal):
                row['amount'] = float(row['amount'])
        return row

    @staticmethod
    def update(expense_id, user_id, data):
        """Update an expense record (supports partial updates like receipt_url too)."""
        if not data:
            return False

        # Build dynamic update query
        fields = []
        params = []
        for key, val in data.items():
            fields.append(f"{key} = %s")
            params.append(val)
        
        fields_str = ", ".join(fields)
        query = f"""
            UPDATE expenses 
            SET {fields_str}, updated_at = NOW()
            WHERE expense_id = %s AND user_id = %s
        """
        params.extend([expense_id, user_id])
        result = execute_query(query, tuple(params), commit=True)
        return result is not None

    @staticmethod
    def delete(expense_id, user_id):
        """Delete an expense record."""
        query = "DELETE FROM expenses WHERE expense_id = %s AND user_id = %s"
        result = execute_query(query, (expense_id, user_id), commit=True)
        return result is not None

    @staticmethod
    def get_total(user_id, month, year):
        """Get total expenses for a user in a specific month and year."""
        query = """
            SELECT SUM(amount) as total 
            FROM expenses 
            WHERE user_id = %s AND MONTH(expense_date) = %s AND YEAR(expense_date) = %s
        """
        res = execute_query(query, (user_id, month, year), fetchone=True)
        if res and res['total'] is not None:
            return float(res['total'])
        return 0.0

    @staticmethod
    def get_monthly_totals(user_id, months=6):
        """Get monthly expense totals for the past N months."""
        query = """
            SELECT YEAR(expense_date) as year, MONTH(expense_date) as month, SUM(amount) as total
            FROM expenses
            WHERE user_id = %s
            GROUP BY YEAR(expense_date), MONTH(expense_date)
            ORDER BY year DESC, month DESC
            LIMIT %s
        """
        results = execute_query(query, (user_id, months), fetchall=True)
        for row in results:
            if isinstance(row.get('total'), Decimal):
                row['total'] = float(row['total'])
        return results

    @staticmethod
    def get_by_category(user_id, month, year):
        """Get expenses summed by category for a specific month and year."""
        query = """
            SELECT c.name as category_name, c.color as color, c.icon as icon, SUM(e.amount) as total
            FROM expenses e
            JOIN categories c ON e.category_id = c.category_id
            WHERE e.user_id = %s AND MONTH(e.expense_date) = %s AND YEAR(e.expense_date) = %s
            GROUP BY c.category_id, c.name, c.color, c.icon
            ORDER BY total DESC
        """
        results = execute_query(query, (user_id, month, year), fetchall=True)
        for row in results:
            if isinstance(row.get('total'), Decimal):
                row['total'] = float(row['total'])
        return results

    @staticmethod
    def get_recent(user_id, limit=10):
        """Get the most recent N expense records."""
        return Expense.get_all(user_id, filters={'limit': limit})
