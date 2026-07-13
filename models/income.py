from utils.db import execute_query
from decimal import Decimal

class Income:
    @staticmethod
    def create(user_id, category_id, source, amount, payment_method, income_date, notes=""):
        """Create a new income record."""
        query = """
            INSERT INTO income (user_id, category_id, source, amount, payment_method, income_date, notes, created_at, updated_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
        """
        return execute_query(query, (user_id, category_id, source, amount, payment_method, income_date, notes), commit=True)

    @staticmethod
    def get_all(user_id, filters=None):
        """
        Get all income records for a user with optional filters.
        Joins with categories to get category name, icon, and color.
        """
        if filters is None:
            filters = {}

        query = """
            SELECT i.*, c.name as category_name, c.icon as category_icon, c.color as category_color 
            FROM income i
            LEFT JOIN categories c ON i.category_id = c.category_id
            WHERE i.user_id = %s
        """
        params = [user_id]

        if 'category_id' in filters and filters['category_id']:
            query += " AND i.category_id = %s"
            params.append(filters['category_id'])

        if 'date_from' in filters and filters['date_from']:
            query += " AND i.income_date >= %s"
            params.append(filters['date_from'])

        if 'date_to' in filters and filters['date_to']:
            query += " AND i.income_date <= %s"
            params.append(filters['date_to'])

        if 'source' in filters and filters['source']:
            query += " AND i.source LIKE %s"
            params.append(f"%{filters['source']}%")

        if 'search' in filters and filters['search']:
            query += " AND (i.source LIKE %s OR i.notes LIKE %s)"
            search_term = f"%{filters['search']}%"
            params.append(search_term)
            params.append(search_term)

        if 'month' in filters and filters['month']:
            query += " AND MONTH(i.income_date) = %s"
            params.append(filters['month'])

        if 'year' in filters and filters['year']:
            query += " AND YEAR(i.income_date) = %s"
            params.append(filters['year'])

        # Ordering & limits
        order_by = filters.get('order', 'i.income_date DESC, i.income_id DESC')
        query += f" ORDER BY {order_by}"

        if 'limit' in filters and filters['limit']:
            query += " LIMIT %s"
            params.append(int(filters['limit']))

        results = execute_query(query, tuple(params), fetchall=True)
        
        # Inject 'id' mapping for UI/routes
        for row in results:
            row['id'] = row['income_id']
            if isinstance(row.get('amount'), Decimal):
                row['amount'] = float(row['amount'])
        
        return results

    @staticmethod
    def get_by_id(income_id, user_id):
        """Fetch a specific income record."""
        query = """
            SELECT i.*, c.name as category_name, c.icon as category_icon, c.color as category_color 
            FROM income i
            LEFT JOIN categories c ON i.category_id = c.category_id
            WHERE i.income_id = %s AND i.user_id = %s
        """
        row = execute_query(query, (income_id, user_id), fetchone=True)
        if row:
            row['id'] = row['income_id']
            if isinstance(row.get('amount'), Decimal):
                row['amount'] = float(row['amount'])
        return row

    @staticmethod
    def update(income_id, user_id, data):
        """Update an income record."""
        query = """
            UPDATE income 
            SET category_id = %s, source = %s, amount = %s, payment_method = %s, income_date = %s, notes = %s, updated_at = NOW()
            WHERE income_id = %s AND user_id = %s
        """
        params = (
            data.get('category_id'),
            data.get('source'),
            data.get('amount'),
            data.get('payment_method'),
            data.get('income_date'),
            data.get('notes', ''),
            income_id,
            user_id
        )
        result = execute_query(query, params, commit=True)
        return result is not None

    @staticmethod
    def delete(income_id, user_id):
        """Delete an income record."""
        query = "DELETE FROM income WHERE income_id = %s AND user_id = %s"
        result = execute_query(query, (income_id, user_id), commit=True)
        return result is not None

    @staticmethod
    def get_total(user_id, month, year):
        """Get total income for a user in a specific month and year."""
        query = """
            SELECT SUM(amount) as total 
            FROM income 
            WHERE user_id = %s AND MONTH(income_date) = %s AND YEAR(income_date) = %s
        """
        res = execute_query(query, (user_id, month, year), fetchone=True)
        if res and res['total'] is not None:
            return float(res['total'])
        return 0.0

    @staticmethod
    def get_monthly_totals(user_id, months=6):
        """Get monthly income totals for the past N months."""
        # Query monthly aggregates
        query = """
            SELECT YEAR(income_date) as year, MONTH(income_date) as month, SUM(amount) as total
            FROM income
            WHERE user_id = %s
            GROUP BY YEAR(income_date), MONTH(income_date)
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
        """Get income summed by category for a specific month and year."""
        query = """
            SELECT c.name as category_name, c.color as color, c.icon as icon, SUM(i.amount) as total
            FROM income i
            JOIN categories c ON i.category_id = c.category_id
            WHERE i.user_id = %s AND MONTH(i.income_date) = %s AND YEAR(i.income_date) = %s
            GROUP BY c.category_id, c.name, c.color, c.icon
            ORDER BY total DESC
        """
        results = execute_query(query, (user_id, month, year), fetchall=True)
        for row in results:
            if isinstance(row.get('total'), Decimal):
                row['total'] = float(row['total'])
        return results
