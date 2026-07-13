from utils.db import execute_query
from decimal import Decimal

class Budget:
    @staticmethod
    def get_budgets(user_id, month, year):
        """
        Get all budgets for a user for a specific month and year.
        Includes the spent amount for each category in that month/year.
        """
        query = """
            SELECT b.budget_id, b.budget_id as id, b.category_id, b.amount, b.month, b.year,
                   c.name as category_name, c.icon, c.color,
                   (SELECT IFNULL(SUM(e.amount), 0.0) 
                    FROM expenses e 
                    WHERE e.category_id = b.category_id 
                      AND e.user_id = b.user_id 
                      AND MONTH(e.expense_date) = b.month 
                      AND YEAR(e.expense_date) = b.year) as spent
            FROM budgets b
            JOIN categories c ON b.category_id = c.category_id
            WHERE b.user_id = %s AND b.month = %s AND b.year = %s
            ORDER BY c.name ASC
        """
        results = execute_query(query, (user_id, month, year), fetchall=True)
        for row in results:
            if isinstance(row.get('amount'), Decimal):
                row['amount'] = float(row['amount'])
            if isinstance(row.get('spent'), Decimal):
                row['spent'] = float(row['spent'])
        return results

    @staticmethod
    def get_by_id(budget_id):
        """Fetch a specific budget by ID."""
        query = """
            SELECT b.*, c.name as category_name, c.icon, c.color
            FROM budgets b
            JOIN categories c ON b.category_id = c.category_id
            WHERE b.budget_id = %s
        """
        row = execute_query(query, (budget_id,), fetchone=True)
        if row:
            row['id'] = row['budget_id']
            if isinstance(row.get('amount'), Decimal):
                row['amount'] = float(row['amount'])
        return row

    @staticmethod
    def set_budget(user_id, category_id, amount, month, year):
        """Set or update budget for a category, month, and year (upsert)."""
        # Check if budget already exists
        check_query = """
            SELECT budget_id FROM budgets 
            WHERE user_id = %s AND category_id = %s AND month = %s AND year = %s
        """
        existing = execute_query(check_query, (user_id, category_id, month, year), fetchone=True)
        
        if existing:
            # Update existing
            budget_id = existing['budget_id']
            update_query = """
                UPDATE budgets 
                SET amount = %s, updated_at = NOW() 
                WHERE budget_id = %s
            """
            execute_query(update_query, (amount, budget_id), commit=True)
            return budget_id
        else:
            # Insert new
            insert_query = """
                INSERT INTO budgets (user_id, category_id, amount, month, year, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, NOW(), NOW())
            """
            return execute_query(insert_query, (user_id, category_id, amount, month, year), commit=True)

    @staticmethod
    def delete(budget_id, user_id):
        """Delete a budget record."""
        query = "DELETE FROM budgets WHERE budget_id = %s AND user_id = %s"
        result = execute_query(query, (budget_id, user_id), commit=True)
        return result is not None

    @staticmethod
    def get_budget_status(user_id, category_id, month, year):
        """Get budget limit vs actual spent for a single category."""
        query_budget = """
            SELECT amount FROM budgets 
            WHERE user_id = %s AND category_id = %s AND month = %s AND year = %s
        """
        budget_res = execute_query(query_budget, (user_id, category_id, month, year), fetchone=True)
        
        query_spent = """
            SELECT SUM(amount) as spent FROM expenses 
            WHERE user_id = %s AND category_id = %s AND MONTH(expense_date) = %s AND YEAR(expense_date) = %s
        """
        spent_res = execute_query(query_spent, (user_id, category_id, month, year), fetchone=True)
        
        limit = float(budget_res['amount']) if budget_res else 0.0
        spent = float(spent_res['spent']) if spent_res and spent_res['spent'] is not None else 0.0
        remaining = max(0.0, limit - spent)
        percentage = round((spent / limit * 100), 2) if limit > 0 else 0.0
        
        return {
            'limit': limit,
            'spent': spent,
            'remaining': remaining,
            'percentage': percentage,
            'over_budget': spent > limit
        }
